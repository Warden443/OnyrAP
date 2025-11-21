import os
import subprocess
import time

# Colors
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
MAGENTA = "\033[35m"

# Configuration
TOR_UID = "debian-tor" 
TRANS_PORT = "9040"
DNS_PORT = "5353"
VIRTUAL_ADDR_NET = "10.192.0.0/10"

def check_root():
    """Check if the script is running as root."""
    if os.geteuid() != 0:
        print("[-] This script must be run as root.")
        return False
    return True

def get_tor_uid():
    """Get the UID of the Tor user."""
    try:
        uid = subprocess.check_output(["id", "-u", TOR_UID]).decode().strip()
        return uid
    except subprocess.CalledProcessError:
        print(f"[-] Could not find user '{TOR_UID}'. Please ensure Tor is installed and the user exists.")
        return None

def configure_tor():
    """Configure /etc/tor/torrc for transparent proxying."""
    torrc_path = "/etc/tor/torrc"
    backup_path = "/etc/tor/torrc.backup"
    
    required_configs = [
        "VirtualAddrNetworkIPv4 10.192.0.0/10",
        "AutomapHostsOnResolve 1",
        "TransPort 9040",
        "DNSPort 5353"
    ]
    
    if not os.path.exists(torrc_path):
        print(f"[-] {torrc_path} not found. Is Tor installed?")
        return False

    # Backup
    if not os.path.exists(backup_path):
        try:
            subprocess.run(["cp", torrc_path, backup_path], check=True)
            print(f"[+] Backup created at {backup_path}")
        except subprocess.CalledProcessError:
            print("[-] Failed to create backup of torrc.")
            return False

    try:
        with open(torrc_path, 'r') as f:
            content = f.read()
        
        new_content = content
        changes_made = False
        
        for config in required_configs:
            # Check if the config key is already present to avoid duplicates
            # This is a simple check; for more robustness, regex could be used
            key = config.split()[0]
            if key not in content: 
                new_content += f"\n{config}"
                changes_made = True
        
        if changes_made:
            print("[*] Updating torrc configuration...")
            with open(torrc_path, 'w') as f:
                f.write(new_content)
            return True
    except IOError as e:
        print(f"[-] Error editing torrc: {e}")
        return False
    
    return False

def configure_bridges(bridge_lines):
    """Configure Tor to use bridges."""
    torrc_path = "/etc/tor/torrc"
    
    # Basic bridge configuration
    bridge_config = [
        "UseBridges 1",
        "ClientTransportPlugin obfs4 exec /usr/bin/obfs4proxy",
    ]
    
    # Add user provided bridge lines
    for line in bridge_lines:
        bridge_config.append(f"Bridge {line}")
        
    try:
        with open(torrc_path, 'r') as f:
            lines = f.readlines()
            
        # Remove existing bridge configuration to avoid duplicates/conflicts
        new_lines = [line for line in lines if not any(x in line for x in ["UseBridges", "ClientTransportPlugin", "Bridge"])]
        
        # Append new configuration
        new_lines.append("\n# Bridge Configuration added by OnyrAP\n")
        for config in bridge_config:
            new_lines.append(f"{config}\n")
            
        with open(torrc_path, 'w') as f:
            f.writelines(new_lines)
            
        print("[+] Bridges configured successfully.")
        return True
    except IOError as e:
        print(f"[-] Error configuring bridges: {e}")
        return False

DEFAULT_BRIDGES = [
    "obfs4 209.148.46.65:443 74FAD13168806246602538555B5521A0383A1875 cert=ssH+9rP8dG2NLDN2XuFw63hIO/9MNNinLmxQDpVa+7kTOa9/m+tGWT1SmSYpQ9uTBGa6Hw iat-mode=0",
    "obfs4 146.57.248.225:22 10A6CD36A537FCE513A322361547444B393989F0 cert=K1gDtDAIcUfeLqbstggjIw2rtgIKqdIhUlHp82XRqNSq/mtAjp1BIC9vHKJ2FAEpGssTPw iat-mode=0",
    "obfs4 45.145.95.6:27015 C5B7CD6946FF10C5B3E89691A7D3F2C122D2117C cert=TD7PbUO0/0k6xYHMPW3vJxICfkMZNdkRrb63Zhl5j9dW3iRGiCx0A7mPhe5T2EDzQ35+Zw iat-mode=0",
    "obfs4 [2a0c:4d80:42:702::1]:27015 C5B7CD6946FF10C5B3E89691A7D3F2C122D2117C cert=TD7PbUO0/0k6xYHMPW3vJxICfkMZNdkRrb63Zhl5j9dW3iRGiCx0A7mPhe5T2EDzQ35+Zw iat-mode=0",
    "obfs4 51.222.13.177:80 5EDAC3B810E12B01F6FD8050D2FD3E277B289A08 cert=2uplIpLQ0q9+0qMFrK5pkaYRDOe460LL9WHBvatgkuRr/SL31wBOEupaMMJ6koRE6Ld0ew iat-mode=0"
]

def are_bridges_configured():
    """Check if bridges are currently configured in torrc."""
    torrc_path = "/etc/tor/torrc"
    try:
        with open(torrc_path, 'r') as f:
            content = f.read()
        return "UseBridges 1" in content and "Bridge obfs4" in content
    except IOError:
        return False

def use_default_bridges():
    """Configure Tor to use default bridges."""
    return configure_bridges(DEFAULT_BRIDGES)

def disable_bridges():
    """Disable bridges in torrc."""
    torrc_path = "/etc/tor/torrc"
    try:
        with open(torrc_path, 'r') as f:
            lines = f.readlines()
            
        # Remove bridge configuration
        new_lines = [line for line in lines if not any(x in line for x in ["UseBridges", "ClientTransportPlugin", "Bridge"])]
        
        with open(torrc_path, 'w') as f:
            f.writelines(new_lines)
            
        print("[+] Bridges disabled.")
        return True
    except IOError as e:
        print(f"[-] Error disabling bridges: {e}")
        return False

def start_tor_service():
    """Start the Tor service."""
    print("[*] Configuring Tor...")
    configure_tor()
    
    print("[*] Starting Tor service...")
    try:
        subprocess.run(["service", "tor", "restart"], check=True)
        print("[+] Tor service started.")
        time.sleep(2) # Wait for it to initialize
    except subprocess.CalledProcessError:
        print("[-] Failed to start Tor service.")
        return False
    return True

def start_anonymization(use_bridges=False):
    """
    Orchestrates the entire anonymization process.
    """
    # 1. Configure Bridges if requested
    if use_bridges:
        print(f"\n{GREEN}[*] Initializing Tor Anonymization with Bridges...{RESET}")
        if are_bridges_configured():
             print(f"{YELLOW}[*] Custom bridges detected. Using existing configuration...{RESET}")
        else:
             print(f"{YELLOW}[*] No custom bridges found. Applying default Tor Project bridges...{RESET}")
             if use_default_bridges():
                  print(f"{GREEN}[+] Default bridges applied.{RESET}")
             else:
                  print(f"{RED}[-] Failed to apply default bridges.{RESET}")
    else:
        print(f"\n{GREEN}[*] Initializing Tor Anonymization...{RESET}")

    # 2. Randomize Identity & Harden System
    if os.name != 'nt':
        from scripts import system_identity, dns_manager, killswitch, system_hardening
        system_hardening.backup_and_harden()
        system_identity.randomize_identity()
        dns_manager.set_tor_dns()
    
    # 3. Start Tor Service
    if start_tor_service():
        # 4. Setup Network Routing (NAT)
        if setup_iptables():
            # 5. Enable Killswitch
            if os.name != 'nt':
                killswitch.enable_killswitch()
            
            print(f"{GREEN}[+] Traffic is now routed through Tor.{RESET}")
            if use_bridges:
                print(f"{GREEN}[+] Bridges are ENABLED.{RESET}")
            print(f"{YELLOW}[i] Note: Ping (ICMP) is not supported by Tor.{RESET}")
            print(f"\n{BOLD}{MAGENTA}[*] Verify your anonymity here: https://check.torproject.org{RESET}")
            return True
        else:
             print(f"{RED}[-] Failed to configure iptables.{RESET}")
             return False
    else:
        print(f"{RED}[-] Failed to start Tor.{RESET}")
        return False

def stop_tor_service():
    """Stop the Tor service."""
    print("[*] Stopping Tor service...")
    try:
        subprocess.run(["service", "tor", "stop"], check=True)
        print("[+] Tor service stopped.")
    except subprocess.CalledProcessError:
        print("[-] Failed to stop Tor service.")

def setup_iptables():
    """Configure iptables to route traffic through Tor."""
    tor_uid = get_tor_uid()
    if not tor_uid:
        return False

    print("[*] Configuring iptables rules...")
    
    commands = [
        # Flush existing rules
        "iptables -F",
        "iptables -t nat -F",

        # Redirect DNS to Tor's DNSPort
        f"iptables -t nat -A OUTPUT -p udp --dport 53 -j REDIRECT --to-ports {DNS_PORT}",
        f"iptables -t nat -A OUTPUT -p tcp --dport 53 -j REDIRECT --to-ports {DNS_PORT}",

        # Allow Tor user to bypass redirection (avoid infinite loop)
        f"iptables -t nat -A OUTPUT -m owner --uid-owner {tor_uid} -j RETURN",

        # Allow loopback
        "iptables -t nat -A OUTPUT -o lo -j RETURN",

        # Redirect all other TCP traffic to Tor's TransPort
        f"iptables -t nat -A OUTPUT -p tcp --syn -j REDIRECT --to-ports {TRANS_PORT}"
    ]

    try:
        for cmd in commands:
            subprocess.run(cmd.split(), check=True)
        print("[+] Iptables configured successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[-] Error configuring iptables: {e}")
        flush_iptables() # Cleanup on failure
        return False

def flush_iptables():
    """Flush iptables rules to restore normal traffic."""
    print("[*] Flushing iptables rules...")
    commands = [
        "iptables -F",
        "iptables -X",
        "iptables -t nat -F",
        "iptables -t nat -X",
        "iptables -P INPUT ACCEPT",
        "iptables -P FORWARD ACCEPT",
        "iptables -P OUTPUT ACCEPT"
    ]
    
    try:
        for cmd in commands:
            subprocess.run(cmd.split(), check=True)
        print("[+] Iptables flushed. Traffic restored.")
    except subprocess.CalledProcessError as e:
        print(f"[-] Error flushing iptables: {e}")

def get_current_ip():
    """Get the current public IP address with failover."""
    # List of services to try (Redundancy)
    services = [
        "https://api.ipify.org",
        "https://ifconfig.me/ip",
        "https://icanhazip.com",
        "https://ipecho.net/plain"
    ]
    
    # Check if Tor is active to decide strategy
    tor_active = is_tor_active()
    
    # If Tor is active, use SOCKS5 proxy to ensure we use the Tor circuit
    # and avoid potential local DNS/TransProxy issues for this check.
    # --socks5-hostname forces DNS resolution through Tor.
    proxy_args = ["--socks5-hostname", "127.0.0.1:9050"] if tor_active else []
    
    # Increase timeout for Tor (it can be slow)
    timeout_val = 20 if tor_active else 5
    
    for url in services:
        try:
            cmd = ["curl", "-4", "-s", "--max-time", str(timeout_val)] + proxy_args + [url]
            
            ip = subprocess.check_output(
                cmd, 
                timeout=timeout_val + 1,
                stderr=subprocess.DEVNULL
            ).decode().strip()
            
            # Basic validation: IP should be short (not an HTML error page)
            if ip and len(ip) < 20:
                return ip
        except Exception:
            continue
            
    return "Unknown"

def is_tor_active():
    """Check if Tor iptables rules are active."""
    try:
        # Check for the specific redirection rule we add
        # We use TRANS_PORT variable which is defined at the top of this file
        subprocess.check_call(
            ["iptables", "-t", "nat", "-C", "OUTPUT", "-p", "tcp", "--syn", "-j", "REDIRECT", "--to-ports", TRANS_PORT],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return True
    except subprocess.CalledProcessError:
        return False
    except FileNotFoundError:
        return False
