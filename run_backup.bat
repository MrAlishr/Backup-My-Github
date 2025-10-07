@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: Cross-platform GitHub Backup Runner for Windows
:: Color codes
for /f "tokens=2 delims=#" %%a in ('prompt #$H#$E^&echo.^&prompt') do set "DEL=%%a"
set "RED=[91m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "MAGENTA=[95m"
set "CYAN=[96m"
set "NC=[0m"

:: Function to print colored output
:print_status
echo %BLUE%ℹ️  %~1%NC%
goto :eof

:print_success
echo %GREEN%✅ %~1%NC%
goto :eof

:print_warning
echo %YELLOW%⚠️  %~1%NC%
goto :eof

:print_error
echo %RED%❌ %~~1%NC%
goto :eof

:print_info
echo %CYAN%📝 %~1%NC%
goto :eof

:print_platform
echo %MAGENTA%🖥️  Platform: %~1%NC%
goto :eof

:: Function to check Python version
:check_python_version
python --version >nul 2>&1
if errorlevel 1 (
    call :print_error "Python is not installed"
    call :print_info "Install Python 3.7+ from https://www.python.org/downloads/"
    exit /b 1
)

for /f "tokens=2" %%v in ('python --version 2^>^&1') do set python_version=%%v
echo %GREEN%✅ Python %python_version% found%NC%
exit /b 0

:: Function to check Git installation
:check_git_installed
git --version >nul 2>&1
if errorlevel 1 (
    call :print_error "Git is not installed"
    call :print_info "Install Git from https://git-scm.com/download/win"
    exit /b 1
)

for /f "tokens=3" %%v in ('git --version') do set git_version=%%v
call :print_success "Git !git_version! found"
exit /b 0

:: Function to check Python dependencies
:check_dependencies
call :print_info "Checking Python dependencies..."

set missing_packages=
set found_all=1

for %%p in (requests dotenv tqdm) do (
    python -c "import %%p" >nul 2>&1
    if errorlevel 1 (
        set missing_packages=!missing_packages! %%p
        set found_all=0
    )
)

if "!missing_packages!" neq "" (
    call :print_warning "Missing packages: !missing_packages!"
    call :print_info "Installing required packages..."
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        call :print_error "Failed to install dependencies"
        exit /b 1
    )
    call :print_success "Dependencies installed successfully"
) else (
    call :print_success "All dependencies are installed"
)

exit /b 0

:: Function to check .env file
:check_env_file
if not exist ".env" (
    call :print_error ".env file not found!"
    call :print_info "Please create a .env file based on .env.example"
    call :print_info "Template .env.example content:"
    echo.
    echo # GitHub Personal Access Token
    echo # Create at: https://github.com/settings/tokens
    echo # Required scopes: repo, read:org
    echo GITHUB_TOKEN=your_github_token_here
    echo.
    echo # Backup destination path (choose your OS^):
    echo # Windows: D:\GitHub_Backups or /c/Users/YourUser/GitHub_Backups
    echo # Linux: /home/youruser/GitHub_Backups
    echo # macOS: /Users/youruser/GitHub_Backups
    echo BACKUP_PATH=your_backup_path_here
    echo.
    echo # Skip forked repositories (true/false^)
    echo SKIP_FORKS=true
    echo.
    echo # Skip archived repositories (true/false^)
    echo SKIP_ARCHIVED=false
    echo.
    exit /b 1
) else (
    call :print_success ".env file found"
    exit /b 0
)

:: Function to run backup
:run_backup
call :print_info "Starting GitHub Backup..."
echo ==================================================

:: Change to script directory
cd /d "%~dp0"

:: Check requirements
call :check_python_version
if errorlevel 1 exit /b 1

call :check_git_installed
if errorlevel 1 exit /b 1

call :check_dependencies
if errorlevel 1 exit /b 1

call :check_env_file
if errorlevel 1 exit /b 1

:: Check if main.py exists
if not exist "main.py" (
    call :print_error "main.py not found!"
    exit /b 1
)

call :print_info "Running backup script..."
python main.py
if errorlevel 1 (
    call :print_error "Backup failed!"
    exit /b 1
)

call :print_success "Backup completed successfully!"
exit /b 0

:: Main function
:main
:: Detect platform
for /f "tokens=4-5 delims=. " %%i in ('ver') do set "version=%%i.%%j"
if "%OS%"=="Windows_NT" (
    set platform=Windows %version%
) else (
    set platform=Windows %OS%
)

call :print_platform "%platform%"
call :print_info "Python: %python_version%"

:: Run backup
call :run_backup
if errorlevel 1 (
    echo.
    call :print_error "💥 Backup process failed!"
    exit /b 1
)

echo.
call :print_success "🎉 Backup process completed successfully!"
exit /b 0

:: Start main function
call :main
