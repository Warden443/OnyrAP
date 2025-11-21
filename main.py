import sys
import os
import time
import signal
from scripts import tor_logic
from scripts import system_identity
from scripts import identity_checker
from scripts import cleaner
from scripts import dns_manager
from scripts import killswitch
from scripts import system_hardening

# Try to import rich, otherwise suggest installation
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text
    from rich.table import Table
    from rich.align import Align
    from rich.prompt import Prompt
    from rich.layout import Layout
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False
    print("Please run 'sudo ./install.sh' to install required dependencies (rich).")

# Fallback Colors & Styles
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
CYAN = "\033[36m"
WHITE = "\033[37m"

if HAS_RICH:
    console = Console()
else:
    class MockConsole:
        def print(self, *args, **kwargs):
            print(*args)
        def input(self, prompt):
            return input(prompt)
    console = MockConsole()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_banner_text():
    banner_path = os.path.join(os.path.dirname(__file__), 'banner', 'logo.txt')
    if os.path.exists(banner_path):
        with open(banner_path, 'r') as f:
            return f.read()
    else:
        return "OnyrAP"

def print_ui():
    clear_screen()
    
    # 1. Banner
    banner_text = get_banner_text()
    
    if HAS_RICH:
        console.print(Panel(Align.center(Text(banner_text, style="bold cyan")), box=box.DOUBLE, border_style="blue"))
        
        # 2. Status
        is_active = False
        if os.name != 'nt':
            is_active = tor_logic.is_tor_active()
        
        status_text = Text()
        status_text.append("STATUS: ", style="bold white")
        if is_active:
            status_text.append("● PROTECTED (Tor Routing Active)", style="bold green")
        else:
            status_text.append("○ UNPROTECTED (Direct Connection)", style="bold red")
        
        console.print(Panel(Align.center(status_text), box=box.ROUNDED, border_style="white"))
        
        # 3. Menu
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Option", justify="right", style="cyan bold")
        table.add_column("Description", justify="left")
        
        table.add_row("[1]", "Start Tor Routing [yellow](Standard)[/yellow]")
        table.add_row("[2]", "Start Tor Routing [yellow](with Bridges)[/yellow]")
        table.add_row("[3]", "Configure Bridges [yellow](Optional)[/yellow]")
        table.add_row("[4]", "Stop Tor Routing  [yellow](Clean up)[/yellow]")
        table.add_row("[5]", "Check System Identity")
        table.add_row("[6]", "Clean Memory & Logs")
        table.add_row("[0]", "Exit")
        
        console.print(Panel(Align.center(table), title="[bold white]MENU[/bold white]", border_style="blue", box=box.ROUNDED))
    else:
        # Fallback UI
        print(CYAN + banner_text + RESET)
        print_status_fallback()
        print(f"{BOLD}{WHITE}[ MENU ]{RESET}")
        print(f"  {CYAN}[1]{RESET} Start Tor Routing {YELLOW}(Standard){RESET}")
        print(f"  {CYAN}[2]{RESET} Start Tor Routing {YELLOW}(with Bridges){RESET}")
        print(f"  {CYAN}[3]{RESET} Configure Bridges {YELLOW}(Optional){RESET}")
        print(f"  {CYAN}[4]{RESET} Stop Tor Routing  {YELLOW}(Clean up){RESET}")
        print(f"  {CYAN}[5]{RESET} Check System Identity")
        print(f"  {CYAN}[6]{RESET} Clean Memory & Logs")
        print(f"  {CYAN}[0]{RESET} Exit")
        print(f"\n{BLUE}{'='*50}{RESET}")

def print_status_fallback():
    is_active = False
    if os.name != 'nt':
        is_active = tor_logic.is_tor_active()
    
    print(f"\n{BOLD}{WHITE} STATUS: {RESET}", end="")
    if is_active:
        print(f"{BOLD}{GREEN}● PROTECTED (Tor Routing Active){RESET}")
    else:
        print(f"{BOLD}{RED}○ UNPROTECTED (Direct Connection){RESET}")
    print(f"{BLUE}{'='*50}{RESET}")

def signal_handler(sig, frame):
    if HAS_RICH:
        console.print(f"\n[bold yellow][!] Ctrl+C detected. Exiting...[/bold yellow]")
    else:
        print(f"\n{YELLOW}[!] Ctrl+C detected. Exiting...{RESET}")
        
    if os.name != 'nt':
        killswitch.disable_killswitch()
        tor_logic.flush_iptables()
        dns_manager.restore_dns()
        system_identity.restore_identity()
        system_hardening.restore_system()
    sys.exit(0)

def main():
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)

    if os.name == 'nt':
        if HAS_RICH:
            console.print("[bold yellow][!] Warning: This script is designed for Linux. Some functions may not work on Windows.[/bold yellow]")
        else:
            print(f"{YELLOW}[!] Warning: This script is designed for Linux. Some functions may not work on Windows.{RESET}")
        time.sleep(2)

    while True:
        print_ui()
        
        try:
            if HAS_RICH:
                choice = Prompt.ask("[cyan]Select an option[/cyan]", choices=["1", "2", "3", "4", "5", "6", "0"], default="0")
            else:
                choice = input(f"{CYAN}Select an option > {RESET}")
            
            if choice == '1':
                if os.name != 'nt' and not tor_logic.check_root():
                    console.input("[blue]Press Enter to continue...[/blue]")
                    continue
                
                tor_logic.start_anonymization(use_bridges=False)
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '2':
                if os.name != 'nt' and not tor_logic.check_root():
                    console.input("[blue]Press Enter to continue...[/blue]")
                    continue
                
                tor_logic.start_anonymization(use_bridges=True)
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '3':
                if HAS_RICH:
                    console.print(Panel("[cyan][*] Configuring Tor Bridges...[/cyan]\n[yellow]Enter your bridge lines (one per line). Type 'done' when finished.\nGet bridges from: https://bridges.torproject.org/options[/yellow]", title="Bridge Config"))
                else:
                    print(f"\n{CYAN}[*] Configuring Tor Bridges...{RESET}")
                    print(f"{YELLOW}Enter your bridge lines (one per line). Type 'done' when finished.{RESET}")
                    print(f"{YELLOW}Get bridges from: https://bridges.torproject.org/options{RESET}")
                
                bridges = []
                while True:
                    if HAS_RICH:
                        line = Prompt.ask("[cyan]>[/cyan]")
                    else:
                        line = input(f"{CYAN}> {RESET}")
                        
                    if line.strip().lower() == 'done':
                        break
                    if line.strip():
                        bridges.append(line.strip())
                
                if bridges:
                    if tor_logic.configure_bridges(bridges):
                        if HAS_RICH: console.print("[green][+] Bridges saved. They will be used next time you start Tor.[/green]")
                        else: print(f"{GREEN}[+] Bridges saved. They will be used next time you start Tor.{RESET}")
                    else:
                        if HAS_RICH: console.print("[red][-] Failed to save bridges.[/red]")
                        else: print(f"{RED}[-] Failed to save bridges.{RESET}")
                else:
                    if HAS_RICH: console.print("[yellow][*] No bridges entered. Disabling bridges...[/yellow]")
                    else: print(f"{YELLOW}[*] No bridges entered. Disabling bridges...{RESET}")
                    tor_logic.disable_bridges()
                
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '4':
                if os.name != 'nt' and not tor_logic.check_root():
                    console.input("[blue]Press Enter to continue...[/blue]")
                    continue

                if HAS_RICH: console.print("\n[yellow][*] Stopping Tor Routing...[/yellow]")
                else: print(f"\n{YELLOW}[*] Stopping Tor Routing...{RESET}")
                
                if os.name != 'nt':
                    killswitch.disable_killswitch()
                    tor_logic.flush_iptables()
                    tor_logic.stop_tor_service()
                    dns_manager.restore_dns()
                    system_identity.restore_identity()
                    system_hardening.restore_system()
                    
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '5':
                identity_checker.show_identity()
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '6':
                cleaner.perform_cleanup()
                console.input(f"\n[blue]Press Enter to continue...[/blue]")

            elif choice == '0':
                if HAS_RICH: console.print("\n[yellow][*] Exiting...[/yellow]")
                else: print(f"\n{YELLOW}[*] Exiting...{RESET}")
                
                if os.name != 'nt':
                    killswitch.disable_killswitch()
                    tor_logic.flush_iptables()
                    dns_manager.restore_dns()
                    system_identity.restore_identity()
                    system_hardening.restore_system()
                sys.exit(0)

        except KeyboardInterrupt:
            signal_handler(None, None)
        except Exception as e:
            if HAS_RICH: console.print(f"[red][-] An error occurred: {e}[/red]")
            else: print(f"{RED}[-] An error occurred: {e}{RESET}")
            console.input("Press Enter to continue...")

if __name__ == "__main__":
    main()
