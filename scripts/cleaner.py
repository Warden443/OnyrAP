import os
import subprocess
import time

# Colors
RESET = "\033[0m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"

def clean_logs():
    print(f"{YELLOW}[*] Cleaning logs...{RESET}")
    logs = [
        "/var/log/auth.log",
        "/var/log/syslog",
        "/var/log/messages",
        "/var/log/kern.log",
        "/var/log/wtmp",
        "/var/log/btmp",
        "/var/log/lastlog",
        "/var/log/faillog",
        "/var/log/apache2/access.log",
        "/var/log/apache2/error.log",
        "/var/log/nginx/access.log",
        "/var/log/nginx/error.log",
        "/var/log/mysql/error.log",
        "/var/log/cron",
        "/var/log/debug",
        "/var/log/mail.log",
    ]
    
    # CUPS logs
    cups_dir = "/var/log/cups"
    if os.path.exists(cups_dir):
        for f in os.listdir(cups_dir):
            logs.append(os.path.join(cups_dir, f))

    for log in logs:
        if os.path.exists(log):
            try:
                # Truncate file instead of deleting to preserve permissions
                with open(log, 'w') as f:
                    f.truncate(0)
                print(f"{GREEN}[+] Cleared {log}{RESET}")
            except PermissionError:
                print(f"{RED}[-] Permission denied: {log}{RESET}")
            except Exception as e:
                print(f"{RED}[-] Error clearing {log}: {e}{RESET}")

    # Clear systemd journal
    try:
        print(f"{YELLOW}[*] Vacuuming journalctl...{RESET}")
        subprocess.run(["journalctl", "--rotate"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["journalctl", "--vacuum-time=1s"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"{GREEN}[+] Journalctl cleared.{RESET}")
    except Exception as e:
        print(f"{RED}[-] Error clearing journalctl: {e}{RESET}")

    # Clear Docker logs (if available)
    try:
        subprocess.run("truncate -s 0 $(docker inspect --format='{{.LogPath}}' $(docker ps -qa))", shell=True, stderr=subprocess.DEVNULL)
        print(f"{GREEN}[+] Docker logs cleared (if any).{RESET}")
    except Exception:
        pass

    # Clear Shell Histories & User Data
    user_home = os.path.expanduser("~")
    # If running as root via sudo, we might want the actual user's home too
    sudo_user = os.environ.get('SUDO_USER')
    homes_to_clean = [user_home]
    if sudo_user:
        homes_to_clean.append(os.path.expanduser(f"~{sudo_user}"))
    
    # Deduplicate
    homes_to_clean = list(set(homes_to_clean))

    for home in homes_to_clean:
        files_to_clean = [
            ".bash_history",
            ".zsh_history",
            ".config/fish/fish_history", # Fish shell
            ".local/share/recently-used.xbel"
        ]
        
        for f_name in files_to_clean:
            f_path = os.path.join(home, f_name)
            if os.path.exists(f_path):
                try:
                    with open(f_path, 'w') as f:
                        f.truncate(0)
                    print(f"{GREEN}[+] Cleared {f_path}{RESET}")
                except Exception as e:
                    print(f"{RED}[-] Error clearing {f_path}: {e}{RESET}")

        # Clean Firefox History/Cookies (Optional but recommended for privacy)
        firefox_dir = os.path.join(home, ".mozilla/firefox")
        if os.path.exists(firefox_dir):
            print(f"{YELLOW}[*] Cleaning Firefox data for {home}...{RESET}")
            try:
                # Find all profile directories
                for item in os.listdir(firefox_dir):
                    profile_path = os.path.join(firefox_dir, item)
                    if os.path.isdir(profile_path) and ("default" in item):
                        # Clear specific SQLite DBs
                        for db in ["places.sqlite", "cookies.sqlite", "formhistory.sqlite"]:
                            db_path = os.path.join(profile_path, db)
                            if os.path.exists(db_path):
                                try:
                                    os.remove(db_path)
                                    print(f"{GREEN}[+] Removed {db_path}{RESET}")
                                except Exception:
                                    pass
            except Exception as e:
                print(f"{RED}[-] Error cleaning Firefox: {e}{RESET}")

        # Clean Cache
        cache_dir = os.path.join(home, ".cache")
        if os.path.exists(cache_dir):
            print(f"{YELLOW}[*] Cleaning cache for {home}...{RESET}")
            try:
                subprocess.run(f"rm -rf {cache_dir}/*", shell=True)
                print(f"{GREEN}[+] Cleared {cache_dir}{RESET}")
            except Exception as e:
                print(f"{RED}[-] Error clearing cache: {e}{RESET}")

    # Clean Temp Directories (Safer: > 5 mins old)
    print(f"{YELLOW}[*] Cleaning temporary directories (files > 5m old)...{RESET}")
    temp_dirs = ["/tmp", "/var/tmp"]
    for temp in temp_dirs:
        try:
            # Only delete files accessed more than 5 minutes ago to avoid breaking active processes
            subprocess.run(f"find {temp} -type f -amin +5 -delete", shell=True, stderr=subprocess.DEVNULL)
            print(f"{GREEN}[+] Cleaned old files in {temp}{RESET}")
        except Exception as e:
            print(f"{RED}[-] Error cleaning {temp}: {e}{RESET}")
            
    # Attempt to clear current session history (best effort)
    try:
        subprocess.run("history -c", shell=True)
    except Exception:
        pass

def clean_memory():
    print(f"{YELLOW}[*] Cleaning memory (RAM & Swap)...{RESET}")
    try:
        subprocess.run("sync", shell=True)
        # Drop caches
        with open("/proc/sys/vm/drop_caches", "w") as f:
            f.write("3")
        print(f"{GREEN}[+] RAM caches dropped.{RESET}")
        
        # Swap (if any)
        subprocess.run(["swapoff", "-a"], check=False)
        subprocess.run(["swapon", "-a"], check=False)
        print(f"{GREEN}[+] Swap cleared.{RESET}")
        
    except PermissionError:
        print(f"{RED}[-] Permission denied. Run as root.{RESET}")
    except Exception as e:
        print(f"{RED}[-] Error cleaning memory: {e}{RESET}")

def perform_cleanup():
    if os.name == 'nt':
        print(f"{RED}[!] Not available on Windows.{RESET}")
        return

    clean_logs()
    clean_memory()
    print(f"\n{GREEN}[+] System cleanup complete.{RESET}")

if __name__ == "__main__":
    if os.geteuid() != 0:
        print("[-] This script must be run as root.")
    else:
        perform_cleanup()
