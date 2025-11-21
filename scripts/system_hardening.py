import os
import subprocess
import json

# Colors
RESET = "\033[0m"
GREEN = "\033[32m"
RED = "\033[31m"
YELLOW = "\033[33m"

# Services to disable to prevent leaks
# IMPORTANT: Only disable services that are truly optional and won't break connectivity
TARGET_SERVICES = [
    "avahi-daemon",   # mDNS/DNS-SD (leaks hostname) - SAFE to disable
    "cups",           # Printing (listens on ports) - SAFE to disable
    "cups-browsed",   # Printing discovery - SAFE to disable
    "bluetooth",      # Wireless tracking - SAFE to disable
    # "snapd" - REMOVED: Can break some systems, not critical for anonymity
]

# Sysctl settings to enforce for network hardening
# NOTE: MINIMAL settings - only what's absolutely safe and won't break connectivity
TARGET_SYSCTL = {
    # Disable TCP timestamps (privacy improvement, safe)
    "net.ipv4.tcp_timestamps": "0",
    
    # Enable reverse path filtering (security, generally safe)
    # Commented out as it can sometimes cause issues with complex routing
    # "net.ipv4.conf.all.rp_filter": "1",
    # "net.ipv4.conf.default.rp_filter": "1",
}

BACKUP_FILE = "/tmp/onyrap_hardening_backup.json"

def backup_and_harden():
    """
    Backs up current service states and sysctl values, then disables/modifies them.
    """
    backup_data = {
        "services": {},
        "sysctl": {}
    }

    print(f"{YELLOW}[*] Hardening system (Disabling risky services & tuning sysctl)...{RESET}")

    # 1. Handle Services
    for service in TARGET_SERVICES:
        # Check if service exists first
        try:
            subprocess.run(
                ["systemctl", "list-unit-files", service], 
                check=True, 
                stdout=subprocess.DEVNULL, 
                stderr=subprocess.DEVNULL
            )
        except subprocess.CalledProcessError:
            # Service doesn't exist, skip it
            continue
        
        # Check if active
        try:
            subprocess.check_call(
                ["systemctl", "is-active", "--quiet", service],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            is_active = True
        except subprocess.CalledProcessError:
            is_active = False
        
        backup_data["services"][service] = is_active

        if is_active:
            try:
                subprocess.run(
                    ["systemctl", "stop", service], 
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                print(f"{GREEN}[+] Stopped service: {service}{RESET}")
            except Exception as e:
                print(f"{YELLOW}[!] Could not stop {service} (may not affect anonymity){RESET}")

    # 2. Handle Sysctl
    for key, value in TARGET_SYSCTL.items():
        try:
            # Read current value
            current = subprocess.check_output(
                ["sysctl", "-n", key], 
                stderr=subprocess.DEVNULL
            ).decode().strip()
            backup_data["sysctl"][key] = current
            
            # Set new value
            subprocess.run(
                ["sysctl", "-w", f"{key}={value}"], 
                check=True, 
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            # Key might not exist (e.g. ipv6 disabled in kernel boot)
            # This is fine, just skip it
            pass
    
    print(f"{GREEN}[+] Sysctl parameters hardened.{RESET}")

    # Save backup
    try:
        with open(BACKUP_FILE, 'w') as f:
            json.dump(backup_data, f)
    except Exception as e:
        print(f"{RED}[-] Failed to save hardening backup: {e}{RESET}")

def restore_system():
    """
    Restores original service states and sysctl values.
    """
    if not os.path.exists(BACKUP_FILE):
        return

    print(f"{YELLOW}[*] Restoring system configuration (Services & Sysctl)...{RESET}")
    
    try:
        with open(BACKUP_FILE, 'r') as f:
            backup_data = json.load(f)
    except Exception:
        return

    # 1. Restore Sysctl
    for key, original_value in backup_data.get("sysctl", {}).items():
        try:
            subprocess.run(["sysctl", "-w", f"{key}={original_value}"], check=True, stdout=subprocess.DEVNULL)
        except Exception:
            pass

    # 2. Restore Services
    for service, was_active in backup_data.get("services", {}).items():
        if was_active:
            try:
                subprocess.run(["systemctl", "start", service], check=True)
                print(f"{GREEN}[+] Restarted service: {service}{RESET}")
            except Exception:
                print(f"{RED}[-] Failed to restart {service}{RESET}")

    # Remove backup file
    try:
        os.remove(BACKUP_FILE)
    except:
        pass

    print(f"{GREEN}[+] System hardening reverted.{RESET}")
