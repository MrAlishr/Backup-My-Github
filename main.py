import os
import subprocess
import requests
from datetime import datetime
from pathlib import Path
import logging
import shutil
import json

# --- Load environment variables from .env ---
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
BACKUP_PATH = os.getenv('BACKUP_PATH')
SKIP_FORKS = os.getenv('SKIP_FORKS', 'true').lower() == 'true'
SKIP_ARCHIVED = os.getenv('SKIP_ARCHIVED', 'false').lower() == 'true'

if not GITHUB_TOKEN or not BACKUP_PATH:
    raise RuntimeError("GITHUB_TOKEN and BACKUP_PATH must be set in your .env file.")

try:
    from tqdm import tqdm
except ImportError:
    print("tqdm not found. Installing...")
    subprocess.check_call(['pip', 'install', 'tqdm'])
    from tqdm import tqdm

def get_dir_size(path):
    """Return total size of files in directory, in bytes."""
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            try:
                total += os.path.getsize(fp)
            except Exception:
                pass
    return total

def human_readable_size(size, decimal_places=2):
    for unit in ['B','KB','MB','GB','TB']:
        if size < 1024.0:
            return f"{size:.{decimal_places}f} {unit}"
        size /= 1024.0
    return f"{size:.{decimal_places}f} PB"

class GitHubBackup:
    def __init__(self, token, backup_root, skip_forks=True, skip_archived=False, log_file=None):
        self.token = token
        self.backup_root = Path(backup_root)
        self.skip_forks = skip_forks
        self.skip_archived = skip_archived
        self.headers = {
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
        self.stats = {
            'success': 0,
            'failed': 0,
            'updated': 0,
            'pushed': 0,
            'synced': 0,
            'diverged': 0,
            'cloned': 0,
            'skipped': 0,
            'total_size': 0,
            'failed_repos': []
        }
        
        # Setup logging
        self.setup_logging(log_file)
        
    def setup_logging(self, log_file):
        """Setup logging configuration"""
        if log_file:
            log_path = Path(log_file)
        else:
            log_path = self.backup_root / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Clear any existing handlers
        logger = logging.getLogger()
        logger.handlers.clear()
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_path, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Log file: {log_path}")
        
    def get_user_repos(self):
        """Get all user repositories"""
        repos = []
        page = 1
        self.logger.info("Fetching user repositories...")
        while True:
            url = f'{self.base_url}/user/repos?page={page}&per_page=100'
            response = requests.get(url, headers=self.headers)
            if response.status_code != 200:
                self.logger.error(f"Error fetching repositories: {response.status_code}")
                break
            
            data = response.json()
            if not data:
                break
                
            repos.extend(data)
            page += 1
            
        self.logger.info(f"Found {len(repos)} total repositories")
        return repos
    
    def get_org_repos(self, org_name):
        """Get all repositories of an organization"""
        repos = []
        page = 1
        self.logger.info(f"Fetching repositories for organization: {org_name}")
        while True:
            url = f'{self.base_url}/orgs/{org_name}/repos?page={page}&per_page=100'
            response = requests.get(url, headers=self.headers)
            if response.status_code != 200:
                self.logger.error(f"Error fetching repositories for {org_name}: {response.status_code}")
                break
            
            data = response.json()
            if not data:
                break
                
            repos.extend(data)
            page += 1
            
        self.logger.info(f"Found {len(repos)} repositories in {org_name}")
        return repos
    
    def get_user_orgs(self):
        """Get all organizations of the user"""
        self.logger.info("Fetching user organizations...")
        url = f'{self.base_url}/user/orgs'
        response = requests.get(url, headers=self.headers)
        if response.status_code == 200:
            orgs = response.json()
            self.logger.info(f"Found {len(orgs)} organizations")
            return orgs
        return []
    
    def should_skip_repo(self, repo):
        """Determine if a repo should be skipped based on settings"""
        if self.skip_forks and repo.get('fork'):
            return True, "fork"
        if self.skip_archived and repo.get('archived'):
            return True, "archived"
        return False, None

    def _auth_url(self, repo_url):
        return repo_url.replace('https://', f'https://{self.token}@')

    def _run_git(self, dest_path, args, timeout=300):
        return subprocess.run(
            ['git', '-C', str(dest_path)] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

    def _ensure_remote_auth(self, dest_path, repo_url):
        return self._run_git(dest_path, ['remote', 'set-url', 'origin', self._auth_url(repo_url)])

    def _get_current_branch(self, dest_path):
        result = self._run_git(dest_path, ['rev-parse', '--abbrev-ref', 'HEAD'])
        if result.returncode != 0:
            return None
        branch = result.stdout.strip()
        return None if branch == 'HEAD' else branch

    def _ensure_upstream(self, dest_path, branch):
        if self._run_git(dest_path, ['rev-parse', '--abbrev-ref', '@{u}']).returncode == 0:
            return True

        remote_branch = f'origin/{branch}'
        if self._run_git(dest_path, ['rev-parse', '--verify', remote_branch]).returncode != 0:
            default_ref = self._run_git(dest_path, ['symbolic-ref', 'refs/remotes/origin/HEAD'])
            if default_ref.returncode == 0:
                branch = default_ref.stdout.strip().split('/')[-1]
                remote_branch = f'origin/{branch}'
                if self._run_git(dest_path, ['checkout', branch]).returncode != 0:
                    return False
            elif self._run_git(dest_path, ['rev-parse', '--verify', remote_branch]).returncode != 0:
                return False

        return self._run_git(
            dest_path, ['branch', '--set-upstream-to', remote_branch, branch]
        ).returncode == 0

    def _get_ahead_behind(self, dest_path):
        behind = self._run_git(dest_path, ['rev-list', '--count', 'HEAD..@{upstream}'])
        ahead = self._run_git(dest_path, ['rev-list', '--count', '@{upstream}..HEAD'])
        if behind.returncode != 0 or ahead.returncode != 0:
            return None, None
        return int(ahead.stdout.strip()), int(behind.stdout.strip())

    def _sync_repo(self, dest_path, repo_url, repo_name):
        """Fetch, then pull if behind, push if ahead, skip if diverged."""
        self._ensure_remote_auth(dest_path, repo_url)

        fetch = self._run_git(dest_path, ['fetch', 'origin'])
        if fetch.returncode != 0:
            return False, f"fetch failed: {fetch.stderr.strip()}"

        branch = self._get_current_branch(dest_path)
        if not branch:
            self.logger.warning(f"{repo_name}: detached HEAD, skipping sync")
            print(f"  Skipped: {repo_name} (detached HEAD)")
            self.stats['skipped'] += 1
            return True, "skipped"

        if not self._ensure_upstream(dest_path, branch):
            self.logger.warning(f"{repo_name}: no upstream branch configured, skipping sync")
            print(f"  Skipped: {repo_name} (no upstream branch)")
            self.stats['skipped'] += 1
            return True, "skipped"

        ahead, behind = self._get_ahead_behind(dest_path)
        if ahead is None:
            return False, "could not compare with upstream"

        if ahead > 0 and behind > 0:
            msg = f"diverged ({ahead} ahead, {behind} behind) — manual merge required"
            self.logger.warning(f"{repo_name}: {msg}")
            print(f"  ⚠️  Diverged: {repo_name} ({ahead} ahead, {behind} behind) — skipped")
            self.stats['diverged'] += 1
            return True, "diverged"

        if behind > 0:
            print(f"  Pulling: {repo_name} ({behind} commit(s) behind)")
            self.logger.info(f"Pulling {repo_name}: {behind} commit(s) behind")
            pull = self._run_git(dest_path, ['pull', '--ff-only'])
            if pull.returncode != 0:
                return False, f"pull failed: {pull.stderr.strip()}"
            self.stats['updated'] += 1
            return True, "pulled"

        if ahead > 0:
            print(f"  Pushing: {repo_name} ({ahead} commit(s) ahead)")
            self.logger.info(f"Pushing {repo_name}: {ahead} commit(s) ahead")
            push = self._run_git(dest_path, ['push'])
            if push.returncode != 0:
                return False, f"push failed: {push.stderr.strip()}"
            self.stats['pushed'] += 1
            return True, "pushed"

        print(f"  Already in sync: {repo_name}")
        self.logger.info(f"{repo_name} already in sync")
        self.stats['synced'] += 1
        return True, "synced"

    def clone_or_update_repo(self, repo_url, dest_path, repo_name):
        """Clone a new repository or sync an existing one with its remote."""
        try:
            is_update = dest_path.exists()

            if dest_path.exists():
                git_dir = dest_path / '.git'
                if not git_dir.exists():
                    self.logger.warning(
                        f"{repo_name} exists but is not a git repository. Removing and recloning."
                    )
                    shutil.rmtree(dest_path, ignore_errors=True)
                    is_update = False
                else:
                    print(f"  Syncing: {repo_name}")
                    self.logger.info(f"Syncing: {repo_name}")
                    ok, status = self._sync_repo(dest_path, repo_url, repo_name)
                    if not ok:
                        self.logger.error(f"Sync failed for {repo_name}: {status}")
                        self.stats['failed'] += 1
                        self.stats['failed_repos'].append(repo_name)
                        return False
                    self.stats['success'] += 1
                    size = get_dir_size(dest_path)
                    self.stats['total_size'] += size
                    return True

            if not is_update:
                print(f"  Cloning: {repo_name}")
                self.logger.info(f"Cloning: {repo_name}")
                subprocess.run(
                    ['git', 'clone', '--quiet', self._auth_url(repo_url), str(dest_path)],
                    check=True,
                    capture_output=True,
                    timeout=600,
                )
                self.stats['cloned'] += 1
                self.stats['success'] += 1
                size = get_dir_size(dest_path)
                self.stats['total_size'] += size

            return True
        except subprocess.TimeoutExpired:
            self.logger.error(f"Timeout while processing {repo_name}")
            self.stats['failed'] += 1
            self.stats['failed_repos'].append(repo_name)
            return False
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Error with {repo_name}: {e}")
            self.stats['failed'] += 1
            self.stats['failed_repos'].append(repo_name)
            if hasattr(e, 'stderr') and e.stderr:
                error_msg = e.stderr.decode(errors='ignore') if isinstance(e.stderr, bytes) else e.stderr
                self.logger.error(f"Details: {error_msg}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error with {repo_name}: {e}")
            self.stats['failed'] += 1
            self.stats['failed_repos'].append(repo_name)
            return False

    def print_repo_info(self, repo, dest_path):
        """Prints info about the repo and its size if available."""
        print(f"    Name: {repo.get('name')}")
        print(f"    Description: {repo.get('description', 'N/A')}")
        print(f"    Stars: {repo.get('stargazers_count', 0)}, Forks: {repo.get('forks_count', 0)}, Language: {repo.get('language', 'N/A')}")
        if repo.get('archived'):
            print(f"    ⚠️  ARCHIVED")
        print(f"    URL: {repo.get('html_url')}")
        # Show repo size from GitHub API (in KB)
        api_size_kb = repo.get('size')
        if api_size_kb is not None:
            print(f"    GitHub Reported Size: {human_readable_size(api_size_kb * 1024)}")
        # Show actual disk size if available
        if dest_path.exists():
            actual_size = get_dir_size(dest_path)
            print(f"    Local Repo Size: {human_readable_size(actual_size)}")

    def backup_personal_repos(self):
        """Backup personal repositories into a 'Personal' folder and show info/size."""
        print("\n\033[1;36m=== Backing up personal repositories ===\033[0m")
        self.logger.info("Starting personal repositories backup")
        
        repos = self.get_user_repos()
        personal_repos = [r for r in repos if r['owner']['type'] == 'User']
        
        # Filter repos based on settings
        filtered_repos = []
        for repo in personal_repos:
            should_skip, reason = self.should_skip_repo(repo)
            if should_skip:
                self.stats['skipped'] += 1
                self.logger.info(f"Skipping {repo['name']} ({reason})")
            else:
                filtered_repos.append(repo)
        
        if not filtered_repos:
            print("\033[1;33mNo personal repositories to backup.\033[0m")
            self.logger.info("No personal repositories to backup")
            return

        personal_path = self.backup_root / "Personal"
        personal_path.mkdir(parents=True, exist_ok=True)

        with tqdm(total=len(filtered_repos), desc="Personal Repos", 
                  bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]") as pbar:
            for repo in filtered_repos:
                repo_name = repo['name']
                repo_url = repo['clone_url']
                dest_path = personal_path / repo_name
                print(f"\n\033[1;34mBacking up: {repo_name}\033[0m")
                self.print_repo_info(repo, dest_path)
                self.clone_or_update_repo(repo_url, dest_path, repo_name)
                # Show size after backup
                if dest_path.exists():
                    actual_size = get_dir_size(dest_path)
                    print(f"    Local Repo Size After Backup: {human_readable_size(actual_size)}")
                pbar.set_postfix_str(f"Last: {repo_name}")
                pbar.update(1)

    def backup_org_repos(self):
        """Backup organization repositories"""
        print("\n\033[1;36m=== Backing up organization repositories ===\033[0m")
        self.logger.info("Starting organization repositories backup")
        
        orgs = self.get_user_orgs()
        
        if not orgs:
            print("\033[1;33mNo organizations found.\033[0m")
            self.logger.info("No organizations found")
            return
        
        for org in orgs:
            org_name = org['login']
            print(f"\n\033[1;35mOrganization: {org_name}\033[0m")
            self.logger.info(f"Processing organization: {org_name}")
            
            org_path = self.backup_root / f"org_{org_name}"
            org_path.mkdir(parents=True, exist_ok=True)
            
            repos = self.get_org_repos(org_name)
            
            # Filter repos based on settings
            filtered_repos = []
            for repo in repos:
                should_skip, reason = self.should_skip_repo(repo)
                if should_skip:
                    self.stats['skipped'] += 1
                    self.logger.info(f"Skipping {repo['name']} ({reason})")
                else:
                    filtered_repos.append(repo)
            
            if not filtered_repos:
                print(f"  \033[1;33mNo repositories to backup in {org_name}.\033[0m")
                self.logger.info(f"No repositories to backup in {org_name}")
                continue

            with tqdm(total=len(filtered_repos), desc=f"{org_name} Repos", 
                      bar_format="{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]") as pbar:
                for repo in filtered_repos:
                    repo_name = repo['name']
                    repo_url = repo['clone_url']
                    dest_path = org_path / repo_name
                    print(f"\n\033[1;34mBacking up: {repo_name}\033[0m")
                    self.clone_or_update_repo(repo_url, dest_path, repo_name)
                    pbar.set_postfix_str(f"Last: {repo_name}")
                    pbar.update(1)
    
    def save_backup_summary(self):
        """Save backup summary to JSON file"""
        summary_file = self.backup_root / f"backup_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        summary = {
            'timestamp': datetime.now().isoformat(),
            'statistics': {
                'total_processed': self.stats['success'] + self.stats['failed'],
                'successful': self.stats['success'],
                'failed': self.stats['failed'],
                'cloned': self.stats['cloned'],
                'updated': self.stats['updated'],
                'pushed': self.stats['pushed'],
                'synced': self.stats['synced'],
                'diverged': self.stats['diverged'],
                'skipped': self.stats['skipped'],
                'total_size': human_readable_size(self.stats['total_size']),
                'total_size_bytes': self.stats['total_size']
            },
            'failed_repos': self.stats['failed_repos']
        }
        
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Backup summary saved to: {summary_file}")
        return summary
    
    def print_summary(self):
        """Print backup summary"""
        print("\n" + "="*60)
        print("\033[1;32m📊 BACKUP SUMMARY\033[0m")
        print("="*60)
        print(f"✅ Successful: {self.stats['success']}")
        print(f"   ├─ Cloned: {self.stats['cloned']}")
        print(f"   ├─ Pulled: {self.stats['updated']}")
        print(f"   ├─ Pushed: {self.stats['pushed']}")
        print(f"   ├─ In sync: {self.stats['synced']}")
        print(f"   └─ Diverged (skipped): {self.stats['diverged']}")
        print(f"❌ Failed: {self.stats['failed']}")
        print(f"⏭️  Skipped: {self.stats['skipped']}")
        print(f"💾 Total Size: {human_readable_size(self.stats['total_size'])}")
        
        if self.stats['failed_repos']:
            print(f"\n\033[1;31m⚠️  Failed Repositories:\033[0m")
            for repo in self.stats['failed_repos']:
                print(f"   - {repo}")
        
        print("="*60)
        
        self.logger.info("Backup Summary:")
        self.logger.info(
            f"Successful: {self.stats['success']} "
            f"(Cloned: {self.stats['cloned']}, Pulled: {self.stats['updated']}, "
            f"Pushed: {self.stats['pushed']}, Up to date: {self.stats['synced']}, "
            f"Diverged: {self.stats['diverged']})"
        )
        self.logger.info(f"Failed: {self.stats['failed']}, Skipped: {self.stats['skipped']}")
        self.logger.info(f"Total Size: {human_readable_size(self.stats['total_size'])}")
    
    def run_backup(self):
        """Run full backup"""
        start_time = datetime.now()
        print(f"\033[1;32m🚀 Backup started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}\033[0m")
        print(f"\033[1;34m📁 Backup path: {self.backup_root}\033[0m")
        print(f"\033[1;33m⚙️  Skip forks: {self.skip_forks}, Skip archived: {self.skip_archived}\033[0m")
        
        self.logger.info("="*60)
        self.logger.info(f"Backup started at: {start_time}")
        self.logger.info(f"Backup path: {self.backup_root}")
        self.logger.info(f"Skip forks: {self.skip_forks}, Skip archived: {self.skip_archived}")
        
        # Create main backup folder
        self.backup_root.mkdir(parents=True, exist_ok=True)
        
        try:
            # Backup personal repositories
            self.backup_personal_repos()
            
            # Backup organization repositories
            self.backup_org_repos()
            
            # Print and save summary
            self.print_summary()
            self.save_backup_summary()
            
            end_time = datetime.now()
            duration = end_time - start_time
            print(f"\n\033[1;32m✅ Backup completed at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}\033[0m")
            print(f"\033[1;34m⏱️  Duration: {duration}\033[0m")
            
            self.logger.info(f"Backup completed at: {end_time}")
            self.logger.info(f"Total duration: {duration}")
            self.logger.info("="*60)
            
        except KeyboardInterrupt:
            print("\n\n\033[1;31m⚠️  Backup interrupted by user\033[0m")
            self.logger.warning("Backup interrupted by user")
            self.print_summary()
            self.save_backup_summary()
        except Exception as e:
            print(f"\n\n\033[1;31m❌ Fatal error: {e}\033[0m")
            self.logger.error(f"Fatal error: {e}", exc_info=True)
            self.print_summary()
            self.save_backup_summary()


if __name__ == '__main__':
    # Settings are now loaded from .env
    backup = GitHubBackup(
        token=GITHUB_TOKEN, 
        backup_root=BACKUP_PATH,
        skip_forks=SKIP_FORKS,
        skip_archived=SKIP_ARCHIVED
    )
    backup.run_backup()