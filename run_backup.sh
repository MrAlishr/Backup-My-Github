#!/bin/bash
# Cross-platform GitHub Backup Runner for Linux and macOS
# Works on Unix-like systems

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${CYAN}📝 $1${NC}"
}

print_platform() {
    echo -e "${MAGENTA}🖥️  Platform: $1${NC}"
}

# Function to check Python version
check_python_version() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed"
        print_info "Install Python 3.7+ from https://www.python.org/downloads/"
        return 1
    fi
    
    python_version=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    required_version="3.7"
    
    if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
        print_error "Python $required_version or higher is required (found $python_version)"
        return 1
    fi
    
    print_success "Python $python_version found"
    return 0
}

# Function to check Git installation
check_git_installed() {
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed"
        print_info "Install Git from:"
        print_info "  Linux: sudo apt-get install git (Ubuntu/Debian) or sudo yum install git (RHEL/CentOS)"
        print_info "  macOS: brew install git or download from https://git-scm.com"
        return 1
    fi
    
    git_version=$(git --version | cut -d' ' -f3)
    print_success "Git $git_version found"
    return 0
}

# Function to check Python dependencies
check_dependencies() {
    print_info "Checking Python dependencies..."
    
    missing_packages=()
    
    for package in requests dotenv tqdm; do
        if ! python3 -c "import $package" &> /dev/null; then
            missing_packages+=("$package")
        fi
    done
    
    if [ ${#missing_packages[@]} -gt 0 ]; then
        print_warning "Missing packages: ${missing_packages[*]}"
        print_info "Installing required packages..."
        if ! python3 -m pip install -r requirements.txt; then
            print_error "Failed to install dependencies"
            return 1
        fi
        print_success "Dependencies installed successfully"
    else
        print_success "All dependencies are installed"
    fi
    
    return 0
}

# Function to check .env file
check_env_file() {
    if [ ! -f ".env" ]; then
        print_error ".env file not found!"
        print_info "Please create a .env file based on .env.example"
        print_info "Template .env.example content:"
        cat << 'EOF'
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
EOF
        return 1
    else
        print_success ".env file found"
        return 0
    fi
}

# Function to run backup
run_backup() {
    print_info "Starting GitHub Backup..."
    echo "=================================================="
    
    # Change to script directory
    cd "$(dirname "$0")"
    
    # Check requirements
    if ! check_python_version; then
        return 1
    fi
    
    if ! check_git_installed; then
        return 1
    fi
    
    if ! check_dependencies; then
        return 1
    fi
    
    if ! check_env_file; then
        return 1
    fi
    
    # Check if main.py exists
    if [ ! -f "main.py" ]; then
        print_error "main.py not found!"
        return 1
    fi
    
    print_info "Running backup script..."
    if python3 main.py; then
        print_success "Backup completed successfully!"
        return 0
    else
        print_error "Backup failed!"
        return 1
    fi
}

# Main function
main() {
    # Detect platform
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        platform="Linux $(uname -r)"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        platform="macOS $(sw_vers -productVersion)"
    else
        platform="Unix-like $(uname -s)"
    fi
    
    print_platform "$platform"
    print_info "Python: $(python3 --version)"
    
    # Run backup
    if run_backup; then
        echo ""
        print_success "🎉 Backup process completed successfully!"
        exit 0
    else
        echo ""
        print_error "💥 Backup process failed!"
        exit 1
    fi
}

# Run main function
main "$@"
