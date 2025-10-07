#!/usr/bin/env python3
"""
Cross-Platform Setup Verification Script
Verifies all components of the GitHub Backup Script are properly set up
"""

import os
import sys
import platform
from pathlib import Path
import subprocess

def print_banner():
    """Print verification banner"""
    print("=" * 60)
    print("🔍 GitHub Backup Script - Cross-Platform Verification")
    print("=" * 60)
    print()

def print_section(title):
    """Print section header"""
    print(f"📋 {title}")
    print("-" * 40)

def check_file_exists(filepath, description):
    """Check if a file exists and print status"""
    path = Path(filepath)
    if path.exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} (NOT FOUND)")
        return False

def check_python_version():
    """Check Python version"""
    print_section("Python Version Check")
    
    if sys.version_info < (3, 7):
        print(f"❌ Python version too old: {sys.version}")
        print("   Required: Python 3.7+")
        return False
    else:
        print(f"✅ Python version: {sys.version}")
        return True

def check_required_files():
    """Check all required files exist"""
    print_section("Required Files Check")
    
    files_to_check = [
        ("main.py", "Main backup script"),
        ("run_backup.py", "Python-based runner"),
        ("run_backup.sh", "Unix/Linux/macOS runner"),
        ("run_backup.bat", "Windows runner"),
        ("requirements.txt", "Python dependencies"),
        (".env.example", "Environment template"),
        (".env", "Environment configuration"),
        ("README.md", "Documentation"),
    ]
    
    all_good = True
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_good = False
    
    return all_good

def check_runner_scripts():
    """Check runner scripts are properly formatted"""
    print_section("Runner Scripts Check")
    
    all_good = True
    
    # Check Python runner
    try:
        with open("run_backup.py", "r", encoding="utf-8") as f:
            content = f.read()
            if "#!/usr/bin/env python3" in content:
                print("✅ run_backup.py: Shebang line present")
            else:
                print("⚠️  run_backup.py: Shebang line missing")
            if "check_python_version" in content:
                print("✅ run_backup.py: Python version check present")
            else:
                print("⚠️  run_backup.py: Python version check missing")
    except Exception as e:
        print(f"❌ Error reading run_backup.py: {e}")
        all_good = False
    
    # Check Unix shell script
    try:
        with open("run_backup.sh", "r", encoding="utf-8") as f:
            content = f.read()
            if "#!/bin/bash" in content:
                print("✅ run_backup.sh: Shebang line present")
            else:
                print("⚠️  run_backup.sh: Shebang line missing")
            if "check_python_version" in content:
                print("✅ run_backup.sh: Python version check present")
            else:
                print("⚠️  run_backup.sh: Python version check missing")
    except Exception as e:
        print(f"❌ Error reading run_backup.sh: {e}")
        all_good = False
    
    # Check Windows batch file
    try:
        with open("run_backup.bat", "r", encoding="utf-8") as f:
            content = f.read()
            if "@echo off" in content:
                print("✅ run_backup.bat: Batch file header present")
            else:
                print("⚠️  run_backup.bat: Batch file header missing")
    except Exception as e:
        print(f"❌ Error reading run_backup.bat: {e}")
        all_good = False
    
    return all_good

def check_environment_file():
    """Check .env file is properly configured"""
    print_section("Environment Configuration Check")
    
    if not Path(".env").exists():
        print("❌ .env file not found")
        print("   Please copy .env.example to .env and configure it")
        return False
    
    try:
        with open(".env", "r", encoding="utf-8") as f:
            content = f.read()
            
        checks = [
            ("GITHUB_TOKEN", "GitHub token setting"),
            ("BACKUP_PATH", "Backup path setting"),
            ("SKIP_FORKS", "Skip forks setting"),
            ("SKIP_ARCHIVED", "Skip archived setting"),
        ]
        
        all_good = True
        for key, description in checks:
            if key in content:
                print(f"✅ {description}: present")
            else:
                print(f"❌ {description}: missing")
                all_good = False
        
        # Check if token is placeholder
        if "ghp_" not in content:
            print("⚠️  GitHub token: appears to be placeholder")
        else:
            print("✅ GitHub token: configured (may be placeholder)")
        
        return all_good
        
    except Exception as e:
        print(f"❌ Error reading .env file: {e}")
        return False

def check_dependencies():
    """Check Python dependencies"""
    print_section("Python Dependencies Check")
    
    required_packages = ['requests', 'dotenv', 'tqdm']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}: installed")
        except ImportError:
            print(f"❌ {package}: missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n📦 To install missing packages:")
        print(f"   pip install -r requirements.txt")
        return False
    
    return True

def check_git():
    """Check Git installation"""
    print_section("Git Installation Check")
    
    try:
        result = subprocess.run(['git', '--version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Git: {result.stdout.strip()}")
            return True
        else:
            print("❌ Git: not working properly")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("❌ Git: not found")
        return False

def check_platform_specific():
    """Check platform-specific requirements"""
    print_section("Platform-Specific Requirements")
    
    current_platform = platform.system()
    print(f"🖥️  Current platform: {current_platform}")
    
    if current_platform == "Windows":
        # Check Windows-specific requirements
        print("✅ Windows platform detected")
        print("   - Use run_backup.bat for easy execution")
        print("   - Or use python run_backup.py")
        
    elif current_platform in ["Linux", "Darwin"]:  # Darwin is macOS
        # Check if run_backup.sh has execute permissions
        script_path = Path("run_backup.sh")
        if script_path.exists():
            if os.access(script_path, os.X_OK):
                print("✅ run_backup.sh: executable")
            else:
                print("⚠️  run_backup.sh: not executable")
                print("   Run: chmod +x run_backup.sh")
        else:
            print("❌ run_backup.sh: not found")
    
    return True

def generate_summary(results):
    """Generate verification summary"""
    print_section("Verification Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"✅ Passed: {passed}/{total}")
    
    if all(results.values()):
        print("\n🎉 All checks passed! Your GitHub Backup Script is ready to use.")
        print("\n🚀 Next steps:")
        print("   1. Configure your .env file with GitHub token and backup path")
        print("   2. Choose your runner:")
        print("      - Windows: run_backup.bat")
        print("      - Linux/macOS: ./run_backup.sh")
        print("      - Universal: python run_backup.py")
        print("   3. Run your first backup!")
        return True
    else:
        print(f"\n❌ {total - passed} check(s) failed. Please fix the issues above.")
        return False

def main():
    """Main verification function"""
    print_banner()
    
    # Perform all checks
    checks = {
        "Python Version": check_python_version(),
        "Required Files": check_required_files(),
        "Runner Scripts": check_runner_scripts(),
        "Environment Config": check_environment_file(),
        "Python Dependencies": check_dependencies(),
        "Git Installation": check_git(),
        "Platform Requirements": check_platform_specific(),
    }
    
    # Generate summary
    success = generate_summary(checks)
    
    print("\n" + "=" * 60)
    if success:
        print("✅ Verification completed successfully!")
    else:
        print("❌ Verification completed with issues!")
    print("=" * 60)
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
