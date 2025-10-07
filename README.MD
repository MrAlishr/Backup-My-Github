# 🔄 GitHub Backup Script

Cross-platform script for backing up all GitHub repositories (personal and organizational)

Works on **Windows**, **Linux**, and **macOS**!

## ✨ ویژگی‌ها

- ✅ بکاپ خودکار تمام ریپازیتوری‌های شخصی
- ✅ بکاپ خودکار تمام ریپازیتوری‌های organization ها
- ✅ سازماندهی پوشه‌ها (Personal و org_*)
- ✅ آپدیت هوشمند (اگر بکاپ وجود دارد، فقط pull میکند)
- ✅ گزینه رد کردن fork ها و repository های archived
- ✅ نمایش پیشرفت با progress bar
- ✅ لاگ کامل از تمام عملیات‌ها
- ✅ خلاصه جامع از بکاپ (JSON + Console)
- ✅ مدیریت خطا و retry خودکار
- ✅ نمایش اطلاعات کامل هر repository (ستاره‌ها، زبان، سایز)
- ✅ محاسبه سایز کل بکاپ

## 📋 Prerequisites

### Software
- **Python 3.7+** 
  - Windows: [Download from python.org](https://www.python.org/downloads/)
  - Linux: Usually pre-installed, install with `sudo apt install python3` (Ubuntu/Debian)
  - macOS: Usually pre-installed, install with [Homebrew](https://brew.sh/) or from python.org
- **Git**
  - Windows: [Download from git-scm.com](https://git-scm.com/download/win)
  - Linux: `sudo apt-get install git` (Ubuntu/Debian) or `sudo yum install git` (RHEL/CentOS)
  - macOS: `brew install git` or [Download from git-scm.com](https://git-scm.com/download/mac)

### Python Libraries
Automatically installed by the script, or manually:
```bash
pip install -r requirements.txt
```

### Platform-Specific Notes
- **Windows**: Run from Command Prompt, PowerShell, or Git Bash
- **Linux/macOS**: Ensure script has execute permissions: `chmod +x run_backup.sh`

## 🚀 نصب و راه‌اندازی

### 1️⃣ Download Files
Place all files in a single directory:
```
github-backup/
├── main.py
├── run_backup.py         (Python-based runner - cross-platform)
├── run_backup.sh         (Unix/Linux/macOS runner)
├── run_backup.bat        (Windows runner)
├── requirements.txt
├── .env.example
├── .env                  (Create from .env.example)
└── README.md
```

### 2️⃣ Create GitHub Token

1. Go to [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)
2. Click **"Generate new token (classic)"**
3. Name: `GitHub Backup Script`
4. Enable required permissions:
   - ✅ `repo` (all options)
   - ✅ `read:org`
5. Click **"Generate token"**
6. Copy the token (shown only once!)

### 3️⃣ Create .env File

Copy `.env.example` to `.env`:
```bash
# Windows
copy .env.example .env

# Linux/macOS
cp .env.example .env
```

Then edit the `.env` file:
```env
GITHUB_TOKEN=ghp_your_actual_token_here
BACKUP_PATH=your_backup_path_here
SKIP_FORKS=true
SKIP_ARCHIVED=false
```

**Path Examples by Platform:**
- **Windows**: `D:\GitHub_Backups` or `C:\Users\YourUser\Documents\GitHub_Backups`
- **Linux**: `/home/youruser/GitHub_Backups` or `/home/youruser/backups/github`
- **macOS**: `/Users/youruser/GitHub_Backups` or `/Users/youruser/backups/github`

**Descriptions:**
- `GITHUB_TOKEN`: Token created in the previous step
- `BACKUP_PATH`: Directory path where backups will be saved
- `SKIP_FORKS`: Set to `true` to skip forked repositories
- `SKIP_ARCHIVED`: Set to `true` to skip archived repositories

## 💻 Usage

### Method 1: Simple Execution (Recommended)
Choose the appropriate runner for your platform:

**Windows:**
```bash
# Double-click run_backup.bat or run from command line:
run_backup.bat
```

**Linux/macOS:**
```bash
# Make script executable first:
chmod +x run_backup.sh

# Then run:
./run_backup.sh
```

**Universal (Python-based):**
```bash
python run_backup.py
```

### Method 2: Direct Python Execution
```bash
python main.py
```

## 📁 ساختار پوشه‌های بکاپ

```
D:\GitHub_Backups\
├── Personal\
│   ├── my-awesome-project\
│   ├── another-repo\
│   └── ...
├── org_MyCompany\
│   ├── company-website\
│   ├── internal-tool\
│   └── ...
├── org_OpenSourceOrg\
│   └── ...
├── backup_20250107_143022.log
└── backup_summary_20250107_143530.json
```

## ⏰ Automated Scheduling

### Windows: Task Scheduler
1. Open `Task Scheduler` (Win + R → `taskschd.msc`)
2. Click **"Create Basic Task"**

**General Tab:**
- Name: `GitHub Backup`
- Description: `Automatic backup of all GitHub repositories`
- ✅ Run whether user is logged on or not
- ✅ Run with highest privileges

**Triggers Tab:**
- New Trigger:
  - Begin the task: **On a schedule**
  - Settings: 
    - For weekly backup: Weekly → Sunday, 2:00 AM
    - For monthly backup: Monthly → Day 1, 2:00 AM

**Actions Tab:**
- Action: **Start a program**
- Program/script: Full path to `run_backup.bat`
  ```
  D:\github-backup\run_backup.bat
  ```
- Start in: Project folder path
  ```
  D:\github-backup\
  ```

**Conditions Tab:**
- ✅ Start only if the computer is on AC power (optional)
- ✅ Wake the computer to run this task

**Settings Tab:**
- ✅ Allow task to be run on demand
- ✅ If the task fails, restart every: 10 minutes
- Attempt to restart up to: 3 times

### Linux: Cron Jobs
1. Open crontab for editing:
```bash
crontab -e
```

2. Add a line for automatic backup (example for daily at 2 AM):
```bash
0 2 * * * /usr/bin/python3 /path/to/github-backup/run_backup.py >> /path/to/github-backup/cron.log 2>&1
```

3. Save and exit

### macOS: Launchd/Cron Jobs
1. Create a plist file at `~/Library/LaunchAgents/com.github.backup.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.github.backup</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/path/to/github-backup/run_backup.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>2</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/path/to/github-backup/backup.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/github-backup/backup.log</string>
</dict>
</plist>
```

2. Load the service:
```bash
launchctl load ~/Library/LaunchAgents/com.github.backup.plist
```

3. To check status:
```bash
launchctl list | grep github.backup
```

## 📊 خروجی اسکریپت

### خروجی Console
```
🚀 Backup started at: 2025-10-07 14:30:22
📁 Backup path: D:\GitHub_Backups
⚙️  Skip forks: True, Skip archived: False

=== Backing up personal repositories ===
Found 15 total repositories

Backing up: my-awesome-project
    Name: my-awesome-project
    Description: An awesome project
    Stars: 42, Forks: 8, Language: Python
    URL: https://github.com/username/my-awesome-project
    GitHub Reported Size: 2.5 MB
  Cloning: my-awesome-project
    Local Repo Size After Backup: 2.8 MB

Personal Repos |████████████████████| 15/15 [00:45<00:00, 3.2s/repo]

=== Backing up organization repositories ===
Found 2 organizations

Organization: MyCompany
Found 8 repositories in MyCompany

MyCompany Repos |████████████████████| 8/8 [00:32<00:00, 4.1s/repo]

============================================================
📊 BACKUP SUMMARY
============================================================
✅ Successful: 23
   ├─ Cloned: 5
   └─ Updated: 18
❌ Failed: 0
⏭️  Skipped: 3
💾 Total Size: 156.8 MB
============================================================

✅ Backup completed at: 2025-10-07 14:32:05
⏱️  Duration: 0:01:43
```

### فایل Log
```
2025-10-07 14:30:22,123 - INFO - Log file: D:\GitHub_Backups\backup_20251007_143022.log
2025-10-07 14:30:22,456 - INFO - Backup started at: 2025-10-07 14:30:22.123456
2025-10-07 14:30:22,789 - INFO - Fetching user repositories...
2025-10-07 14:30:23,012 - INFO - Found 15 total repositories
...
```

### فایل Summary (JSON)
```json
{
  "timestamp": "2025-10-07T14:32:05.123456",
  "statistics": {
    "total_processed": 23,
    "successful": 23,
    "failed": 0,
    "cloned": 5,
    "updated": 18,
    "skipped": 3,
    "total_size": "156.8 MB",
    "total_size_bytes": 164453376
  },
  "failed_repos": []
}
```

## 🛠️ عیب‌یابی

### خطا: "GITHUB_TOKEN and BACKUP_PATH must be set"
- مطمئن شوید فایل `.env` در کنار `main.py` وجود دارد
- محتویات فایل `.env` را بررسی کنید
- مطمئن شوید مسیر `BACKUP_PATH` صحیح است و برای سیستم شما مناسب است

### خطا: "Git is not installed"
- **Windows**: Git را از [اینجا](https://git-scm.com/download/win) نصب کنید، بعد از نصب Command Prompt را restart کنید
- **Linux**: `sudo apt-get install git` (Ubuntu/Debian) یا `sudo yum install git` (RHEL/CentOS)
- **macOS**: `brew install git` یا از [https://git-scm.com/download/mac](https://git-scm.com/download/mac) دانلود کنید

### خطا: "Error fetching repositories: 401"
- توکن GitHub شما نامعتبر است
- مطمئن شوید توکن را صحیح کپی کرده‌اید
- توکن جدیدی بسازید

### خطا: "Error fetching repositories: 403"
- محدودیت rate limit GitHub
- چند دقیقه صبر کنید و دوباره تلاش کنید
- یا توکن دسترسی‌های لازم را ندارد

### خطا: "No module named 'requests'" (یا دیگر پکیج‌ها)
- اسکریپت به طور خودکار پکیج‌ها را نصب می‌کند
- دستی نصب کنید: `pip install -r requirements.txt`
- مطمئن شوید pip نصب شده است: `pip --version`

### خطا: "Permission denied" در لینوکس/مک
- مطمئن شوید اسکریپت اجرایی است: `chmod +x run_backup.sh`
- مطمئن شوید به مسیر بکاپ دسترسی دارید: `chmod 755 /path/to/backup/directory`

### خطا مسیر در ویندوز
- از مسیرهای صحیح استفاده کنید: `D:\GitHub_Backups` (نه `D:/GitHub_Backups`)
- از مسیرهای طولانی استفاده نکنید (MAX_PATH محدودیت)
- یا از مسیرهای Git Bash استفاده کنید: `/c/Users/YourUser/GitHub_Backups`

### خطا مسیر در لینوکس/مک
- از مسیرهای کامل استفاده کنید: `/home/youruser/GitHub_Backups`
- مطمئن شوید پوشه وجود دارد و دسترسی نوشتن دارید
- از `mkdir -p /path/to/backup` برای ساخت پوشه‌های والد استفاده کنید

### بکاپ خیلی طول می‌کشد
- این طبیعی است، بسته به تعداد و حجم repository ها
- می‌توانید `SKIP_FORKS=true` را فعال کنید
- برای repository های بزرگ، زمان بیشتری نیاز است

### اسکریپت اجرا نمی‌شود
- **Windows**: روی فایل `run_backup.bat` دابل کلیک کنید
- **Linux/macOS**: مطمئن شوید اسکریپت اجرایی است: `chmod +x run_backup.sh`
- **Python**: `python run_backup.py` را امتحان کنید

### مشکلات مربوط به فایروال/آنتی‌ویروس
- اسکریپت به اینترنت نیاز دارد
- مطمئن شوید GitHub.com و api.github.com مسدود نیستند
- Git ممکن است فایروال را دور بزند

## ✅ Installation Verification

After setting up, verify your installation works:

**Quick Test:**
```bash
# Test Python version
python --version

# Test Git installation
git --version

# Test dependencies
python -c "import requests, dotenv, tqdm; print('All dependencies available')"

# Test runner scripts
# Windows: run_backup.bat
# Linux/macOS: ./run_backup.sh
# Universal: python run_backup.py
```

**Platform-Specific Verification:**

**Windows:**
```bash
# Test with Windows runner
run_backup.bat

# Test with Python runner
python run_backup.py
```

**Linux/macOS:**
```bash
# Make script executable
chmod +x run_backup.sh

# Test runner
./run_backup.sh

# Test with Python runner
python3 run_backup.py
```

**Common Issues:**
- If script fails to start, check you have all required files
- If permission denied, check script permissions on Linux/macOS
- If path errors, verify your `BACKUP_PATH` in `.env` file
- If token errors, verify GitHub token is valid and has correct permissions

## 🔒 امنیت

- ⚠️ **هرگز** فایل `.env` را commit نکنید
- توکن GitHub را با کسی به اشتراک نگذارید
- از توکن با حداقل دسترسی‌های لازم استفاده کنید
- توکن‌های قدیمی را حذف کنید

## 📝 تغییرات پیشنهادی

### افزودن notif کاشن تلگرام
می‌توانید در انتهای متد `run_backup()` یک پیام تلگرام ارسال کنید:

```python
def send_telegram_notification(message):
    import requests
    bot_token = "YOUR_BOT_TOKEN"
    chat_id = "YOUR_CHAT_ID"
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    requests.post(url, json={"chat_id": chat_id, "text": message})
```

### فشرده‌سازی بکاپ‌ها
می‌توانید از `zipfile` یا `tarfile` برای فشرده‌سازی استفاده کنید

### آپلود به Cloud Storage
می‌توانید بکاپ‌ها را به Google Drive، Dropbox یا AWS S3 آپلود کنید

## 📄 لایسنس

MIT License - استفاده آزاد برای همه

## 🤝 مشارکت

پیشنهادات و بهبودها را با Issue یا Pull Request ارسال کنید!

---

**ساخته شده با ❤️ برای جامعه توسعه‌دهندگان ایرانی**
