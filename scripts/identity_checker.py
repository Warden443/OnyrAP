import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from scripts import system_identity
    from scripts import tor_logic
    from scripts import dns_manager
except ImportError:
    # Fallback if run from within the scripts directory
    import system_identity
    import tor_logic
    import dns_manager

# Colors
RESET = "\033[0m"
BOLD = "\033[1m"
BLUE = "\033[34m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"

def show_identity():
    """Retrieves and displays the current system identity information."""
    print(f"\n{CYAN}[*] Retrieving System Identity...{RESET}")
    
    if os.name == 'nt':
            print(f"{RED}[!] Not available on Windows.{RESET}")
            return

    interface = system_identity.get_default_interface()
    hostname = system_identity.get_current_hostname()
    timezone = system_identity.get_current_timezone()
    dns = dns_manager.get_current_dns()
    mac = "Unknown"
    
    if interface:
        try:
            with open(f"/sys/class/net/{interface}/address", "r") as f:
                mac = f.read().strip()
        except Exception:
            mac = "Unknown"
    
    try:
        ip = tor_logic.get_current_ip()
        if not ip or ip == "Unknown":
            ip = f"{RED}Unable to connect{RESET} (Tor not running or no internet)"
    except Exception as e:
        ip = f"{RED}Unable to connect{RESET} (Check if Tor is running)"
    
    print(f"\n{BLUE}{'='*50}{RESET}")
    print(f"{BOLD}Hostname :{RESET} {hostname}")
    print(f"{BOLD}Timezone :{RESET} {timezone}")
    print(f"{BOLD}Public IP:{RESET} {ip}")
    print(f"{BOLD}DNS Srv  :{RESET} {dns}")
    print(f"{BOLD}Interface:{RESET} {interface}")
    print(f"{BOLD}MAC Addr :{RESET} {mac}")
    print(f"{BLUE}{'='*50}{RESET}")
    
    # Check if using Tor
    is_tor = tor_logic.is_tor_active()
    if is_tor:
        print(f"{GREEN}[✓] Tor routing is ACTIVE{RESET}")
    else:
        print(f"{YELLOW}[!] Tor routing is NOT active - You are NOT anonymous{RESET}")
    print(f"{BLUE}{'='*50}{RESET}")

if __name__ == "__main__":
    show_identity()
