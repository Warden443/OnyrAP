import os
import subprocess
import random
import string
import json
import time

# Colors
RESET = "\033[0m"
YELLOW = "\033[33m"

# File to store original settings for rollback
BACKUP_FILE = "identity_backup.json"

def get_default_interface():
    """Get the default network interface."""
    try:
        # Route to 8.8.8.8 to find the interface used for internet
        output = subprocess.check_output(["ip", "route", "get", "8.8.8.8"]).decode()
        # Output format: 8.8.8.8 via 192.168.1.1 dev eth0 src 192.168.1.5 uid 1000
        for part in output.split():
            if part == "dev":
                return output.split()[output.split().index("dev") + 1]
    except Exception:
        return None
    return None

def get_current_hostname():
    return subprocess.check_output(["hostname"]).decode().strip()

def get_current_timezone():
    try:
        # timedatectl show -p Timezone --value
        return subprocess.check_output(["timedatectl", "show", "-p", "Timezone", "--value"]).decode().strip()
    except:
        # Fallback if timedatectl fails
        if os.path.exists("/etc/timezone"):
            with open("/etc/timezone", "r") as f:
                return f.read().strip()
        return "Etc/UTC"

def backup_identity():
    """Backup current identity settings if not already backed up."""
    if os.path.exists(BACKUP_FILE):
        return # Already backed up, don't overwrite with randomized values

    interface = get_default_interface()
    if not interface:
        print("[-] Could not detect network interface.")
        return

    identity = {
        "hostname": get_current_hostname(),
        "timezone": get_current_timezone(),
        "interface": interface
    }
    
    with open(BACKUP_FILE, "w") as f:
        json.dump(identity, f)
    print(f"[+] Original identity backed up to {BACKUP_FILE}")

def generate_random_hostname():
    """Generate a random hostname."""
    length = random.randint(6, 12)
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def get_random_timezone():
    """Get a random timezone from available zones."""
    try:
        zones = subprocess.check_output(["timedatectl", "list-timezones"]).decode().splitlines()
        return random.choice(zones)
    except:
        return "UTC"

def set_hostname(new_hostname):
    """Set system hostname and update /etc/hosts."""
    old_hostname = get_current_hostname()
    
    try:
        subprocess.run(["hostnamectl", "set-hostname", new_hostname], check=True)
        
        hosts_path = "/etc/hosts"
        with open(hosts_path, 'r') as f:
            content = f.read()
        
        if old_hostname in content:
            new_content = content.replace(old_hostname, new_hostname)
            with open(hosts_path, 'w') as f:
                f.write(new_content)
                
        return True
    except Exception as e:
        print(f"[-] Error setting hostname: {e}")
        return False

def randomize_identity():
    """Randomize MAC, Hostname, and Timezone."""
    print("[*] Randomizing System Identity...")
    
    backup_identity()
    
    # 1. Randomize MAC
    interface = get_default_interface()
    if interface:
        print(f"[*] Changing MAC address for {interface}...")
        try:
            subprocess.run(["ip", "link", "set", "dev", interface, "down"], check=True)
            subprocess.run(["macchanger", "-r", interface], check=True)
            subprocess.run(["ip", "link", "set", "dev", interface, "up"], check=True)
            print(f"[+] MAC address randomized for {interface}")
            
            print("[*] Waiting for network to reconnect...")
            for _ in range(10):
                try:
                    ip_out = subprocess.check_output(["ip", "-4", "addr", "show", "dev", interface]).decode()
                    if "inet" in ip_out:
                        print("[+] Network connection restored.")
                        break
                except:
                    pass
                time.sleep(1)
            else:
                print(f"{YELLOW}[!] Warning: Network interface {interface} may not have an IP yet.{RESET}")
        except Exception as e:
            print(f"[-] Failed to change MAC: {e}")
            subprocess.run(["ip", "link", "set", "dev", interface, "up"], check=False)

    # 2. Randomize Hostname
    new_hostname = generate_random_hostname()
    print(f"[*] Setting new hostname: {new_hostname}")
    if set_hostname(new_hostname):
        print("[+] Hostname changed.")

    # 3. Randomize Timezone
    new_timezone = get_random_timezone()
    print(f"[*] Setting new timezone: {new_timezone}")
    try:
        subprocess.run(["timedatectl", "set-timezone", new_timezone], check=True)
        print("[+] Timezone changed.")
    except Exception as e:
        print(f"[-] Failed to change timezone: {e}")

    print("[+] System Identity Randomized.")

def restore_identity():
    """Restore original identity from backup."""
    if not os.path.exists(BACKUP_FILE):
        print("[-] No backup found. Cannot restore identity.")
        return

    print("[*] Restoring System Identity...")
    try:
        with open(BACKUP_FILE, "r") as f:
            identity = json.load(f)
        
        # Restore Hostname
        print(f"[*] Restoring hostname to {identity['hostname']}...")
        set_hostname(identity['hostname'])
        
        # Restore Timezone
        print(f"[*] Restoring timezone to {identity['timezone']}...")
        subprocess.run(["timedatectl", "set-timezone", identity['timezone']], check=True)
        
        # Restore MAC
        interface = identity.get('interface')
        if interface:
            print(f"[*] Restoring MAC address for {interface}...")
            subprocess.run(["ip", "link", "set", "dev", interface, "down"], check=True)
            subprocess.run(["macchanger", "-p", interface], check=True) # -p resets to permanent hardware MAC
            subprocess.run(["ip", "link", "set", "dev", interface, "up"], check=True)

        print("[+] System Identity Restored.")
        
        # Remove backup file
        os.remove(BACKUP_FILE)
        
    except Exception as e:
        print(f"[-] Error restoring identity: {e}")
