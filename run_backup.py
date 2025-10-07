#!/usr/bin/env python3
"""
Cross-platform GitHub Backup Runner
Works on Windows, Linux, and macOS
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    return True

def check_git_installed():
    """Check if Git is installed and accessible"""
    try:
        result = subprocess.run(['git', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Git found: {result.stdout.strip()}")
            return True
        else:
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = ['requests', 'dotenv', 'tqdm']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"⚠️  Missing packages: {', '.join(missing_packages)}")
        print("📦 Installing required packages...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                         check=True, capture_output=True, text=True)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    else:
        print("✅ All dependencies are installed")
        return True

def check_env_file():
    """Check if .env file exists"""
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ Error: .env file not found!")
        print("Please create a .env file based on .env.example")
        print("Template .env.example content:")
        print("""
# GitHub Personal Access Token
# Create at: https://github.com/settings/tokens
# Required scopes: repo, read:org
GITHUB_TOKEN=your_github_token_here

# Backup destination path (choose your OS):
# Windows: D:\\GitHub_Backups or /c/Users/YourUser/GitHub_Backups
# Linux: /home/youruser/GitHub_Backups
# macOS: /Users/youruser/GitHub_Backups
BACKUP_PATH=your_backup_path_here

# Skip forked repositories (true/false)
SKIP_FORKS=true

# Skip archived repositories (true/false)
SKIP_ARCHIVED=false
""")
        return False
    else:
        print("✅ .env file found")
        return True

def run_backup():
    """Run the backup process"""
    print("🚀 Starting GitHub Backup...")
    print("=" * 50)
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Check requirements
    if not check_python_version():
        return False
    
    if not check_git_installed():
        print("❌ Git is required but not installed.")
        print("Please install Git from:")
        print("  Windows: https://git-scm.com/download/win")
        print("  Linux: sudo apt-get install git (Ubuntu/Debian)")
        print("  macOS: brew install git or download from https://git-scm.com")
        return False
    
    if not check_dependencies():
        return False
    
    if not check_env_file():
        return False
    
    # Run the main backup script
    backup_script = Path('main.py')
    if not backup_script.exists():
        print("❌ Error: main.py not found!")
        return False
    
    print("🔄 Running backup script...")
    try:
        result = subprocess.run([sys.executable, str(backup_script)], 
                              check=True)
        print("✅ Backup completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Backup failed with error code: {e.returncode}")
        return False
    except KeyboardInterrupt:
        print("\n❌ Backup interrupted by user")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    """Main function"""
    # Detect platform
    current_platform = platform.system()
    print(f"🖥️  Platform: {current_platform} {platform.release()}")
    print(f"🐍 Python: {sys.version}")
    
    # Run backup
    success = run_backup()
    
    if success:
        print("\n🎉 Backup process completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Backup process failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
