import subprocess
import os
from scripts import tor_logic

def enable_killswitch():
    """
    Enables a strict killswitch that blocks all traffic not routed through Tor.
    """
    tor_uid = tor_logic.get_tor_uid()
    if not tor_uid:
        print("[-] Killswitch failed: Could not find Tor UID.")
        return False

    print("[*] Enabling Killswitch (Blocking non-Tor traffic)...")
    
    # Ensure necessary kernel modules are loaded to avoid issues with NAT/Owner matching
    try:
        subprocess.run(["modprobe", "iptable_nat"], check=False)
        subprocess.run(["modprobe", "ipt_owner"], check=False)
    except Exception:
        pass # Ignore if modprobe fails (might be builtin)

    # 0. Check if Tor is active before applying killswitch
    # If Tor is not running, we might lock ourselves out completely or prevent Tor from starting
    try:
        status = subprocess.run(["systemctl", "is-active", "tor"], stdout=subprocess.PIPE, text=True).stdout.strip()
        if status != "active":
            print("[-] Killswitch aborted: Tor service is not active.")
            return False
    except Exception:
        print("[-] Warning: Could not verify Tor status. Proceeding with caution.")
        
    commands = [
        # 0. DROP IPv6 entirely
        "ip6tables -P INPUT DROP",
        "ip6tables -P FORWARD DROP",
        "ip6tables -P OUTPUT DROP",

        # 1. Set default policies to DROP
        "iptables -P INPUT DROP",
        "iptables -P FORWARD DROP",
        "iptables -P OUTPUT DROP",
        
        # --- ALLOW RULES ---
        
        # 2. Allow Loopback INPUT
        "iptables -A INPUT -i lo -j ACCEPT",

        # 3. Allow Tor User Traffic
        f"iptables -A OUTPUT -m owner --uid-owner {tor_uid} -p tcp -j ACCEPT",
        f"iptables -A OUTPUT -o lo -m owner --uid-owner {tor_uid} -j ACCEPT",
        f"iptables -A OUTPUT -m owner --uid-owner {tor_uid} -p udp --dport 53 -j ACCEPT",
        f"iptables -A OUTPUT -m owner --uid-owner {tor_uid} -p tcp --dport 53 -j ACCEPT",
        
        # 4. Allow Loopback OUTPUT
        f"iptables -A OUTPUT -o lo -p tcp --dport {tor_logic.TRANS_PORT} -j ACCEPT",
        f"iptables -A OUTPUT -o lo -p udp --dport {tor_logic.DNS_PORT} -j ACCEPT",
        "iptables -A OUTPUT -o lo -p tcp --dport 9050 -j ACCEPT", # SOCKS5
        "iptables -A OUTPUT -o lo -p tcp --dport 9051 -j ACCEPT", # ControlPort

        # 5. Allow Established Connections
        "iptables -A INPUT -p tcp -m state --state ESTABLISHED,RELATED -j ACCEPT",
        "iptables -A OUTPUT -p tcp -m state --state ESTABLISHED -j ACCEPT",
        
        # 6. Allow Tor Virtual Network
        f"iptables -A OUTPUT -d {tor_logic.VIRTUAL_ADDR_NET} -p tcp -j ACCEPT",

        # --- BLOCK RULES ---

        # 7. Block Dangerous Local Ranges & Leaks
        "iptables -A OUTPUT -d 127.0.0.53 -j DROP",
        "iptables -A OUTPUT -d 169.254.0.0/16 -j DROP",
        
        # 8. DROP everything else explicitly
        "iptables -A OUTPUT -p udp -j DROP",
        "iptables -A OUTPUT -p icmp -j DROP"
    ]
    
    try:
        # Apply rules
        for cmd in commands:
            subprocess.run(cmd.split(), check=True)
        print("[+] Killswitch ENABLED. Non-Tor traffic is blocked.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[-] Failed to enable killswitch: {e}")
        disable_killswitch()
        return False

def disable_killswitch():
    """
    Disables the killswitch and restores default ACCEPT policies.
    """
    print("[*] Disabling Killswitch...")
    commands = [
        "iptables -P INPUT ACCEPT",
        "iptables -P FORWARD ACCEPT",
        "iptables -P OUTPUT ACCEPT",
        "iptables -F", # Flush all filter rules
        
        # Flush IPv6 as well
        "ip6tables -P INPUT ACCEPT",
        "ip6tables -P FORWARD ACCEPT",
        "ip6tables -P OUTPUT ACCEPT",
        "ip6tables -F"
    ]
    
    try:
        for cmd in commands:
            subprocess.run(cmd.split(), check=True)
        print("[+] Killswitch DISABLED. Traffic restrictions removed.")
    except subprocess.CalledProcessError as e:
        print(f"[-] Failed to disable killswitch: {e}")
