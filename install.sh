#!/bin/bash

# Logging
LOGFILE="/var/log/onyrap_install.log"
exec > >(tee -a "$LOGFILE") 2>&1

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}[*] OnyrAP Installer${NC}"

# 1. Check Root
if [ "$EUID" -ne 0 ]; then 
  echo -e "${RED}[-] Please run as root.${NC}"
  exit 1
fi

# 2. Detect Distribution (Debian/Ubuntu check)
if ! command -v apt-get >/dev/null 2>&1; then
    echo -e "${RED}[-] This installer only supports Debian/Ubuntu based systems.${NC}"
    exit 1
fi

# 3. Check Python Version
if command -v python3 >/dev/null 2>&1; then
    PYV=$(python3 -c 'import sys; print(sys.version_info.major)')
    if [ "$PYV" -lt 3 ]; then
        echo -e "${RED}[-] Python 3 is required.${NC}"
        exit 1
    fi
else
    echo -e "${RED}[-] Python 3 is not installed.${NC}"
    # We will try to install it later
fi

show_menu() {
    echo -e "\n${YELLOW}[ SELECT INSTALLATION OPTION ]${NC}"
    echo "1) Install Dependencies (Standard)"
    echo "2) Repair Permissions"
    echo "3) Verify Installation"
    echo "4) Exit"
    echo -n "Select an option: "
    read choice
}

install_dependencies() {
    echo -e "${BLUE}[*] Updating package lists...${NC}"
    if ! apt-get update -y; then
        echo -e "${RED}[-] Failed to update package lists.${NC}"
        return 1
    fi

    echo -e "${BLUE}[*] Installing system dependencies...${NC}"
    PACKAGES="tor curl python3 python3-pip iptables macchanger obfs4proxy"
    if ! apt-get install -y $PACKAGES; then
        echo -e "${RED}[-] Failed to install dependencies.${NC}"
        return 1
    fi

    echo -e "${BLUE}[*] Installing Python libraries (rich)...${NC}"
    # Try installing rich globally (safely if possible)
    pip3 install rich --break-system-packages 2>/dev/null || pip3 install rich
    
    repair_permissions
    verify_installation
}

repair_permissions() {
    echo -e "${BLUE}[*] Configuring permissions...${NC}"
    chmod +x main.py
    if [ -d "scripts" ]; then
        chmod +x scripts/*.py
    fi
    echo -e "${GREEN}[+] Permissions updated.${NC}"
}

verify_installation() {
    echo -e "${BLUE}[*] Verifying installation...${NC}"
    MISSING=0
    
    for cmd in tor curl python3 iptables macchanger obfs4proxy; do
        if ! command -v $cmd >/dev/null; then
            echo -e "${RED}[-] Missing command: $cmd${NC}"
            MISSING=1
        else
            echo -e "${GREEN}[+] Found: $cmd${NC}"
        fi
    done

    # Check for rich
    if python3 -c "import rich" >/dev/null 2>&1; then
        echo -e "${GREEN}[+] Found Python library: rich${NC}"
    else
        echo -e "${YELLOW}[!] Python library 'rich' not found (UI will be basic).${NC}"
    fi

    if [ $MISSING -eq 0 ]; then
        echo -e "${GREEN}[+] All dependencies are installed correctly!${NC}"
        echo -e "${BLUE}[*] You can now run the tool with: sudo python3 main.py${NC}"
    else
        echo -e "${RED}[-] Some dependencies are missing. Please check the logs.${NC}"
    fi
}

# Main Loop
while true; do
    show_menu
    case $choice in
        1)
            install_dependencies
            break
            ;;
        2)
            repair_permissions
            break
            ;;
        3)
            verify_installation
            break
            ;;
        4)
            echo "Exiting..."
            exit 0
            ;;
        *)
            echo -e "${RED}Invalid option.${NC}"
            ;;
    esac
done
