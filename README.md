<!-- Improved compatibility of back to top link -->
<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![Contributors][contributors-shield]][contributors-url]
[![Forks][forks-shield]][forks-url]
[![Stargazers][stars-shield]][stars-url]
[![Issues][issues-shield]][issues-url]
[![MIT License][license-shield]][license-url]

<!-- PROJECT LOGO -->
<br />
<div align="center">
  <a href="https://github.com/warden443/OnyrAP">
    <img src="https://cdn.pixabay.com/photo/2023/10/03/10/49/anonymous-8291223_1280.png" alt="Logo" width="200">
  </a>

  <h3 align="center">OnyrAP - Tor Network Anonymizer</h3>

  <p align="center">
    A powerful, all-in-one anonymization toolkit for Linux systems
    <br />
    <a href="#usage"><strong>Explore the docs »</strong></a>
    <br />
    <br />
    <a href="#getting-started">Quick Start</a>
    ·
    <a href="https://github.com/warden443/OnyrAP/issues">Report Bug</a>
    ·
    <a href="https://github.com/warden443/OnyrAP/issues">Request Feature</a>
  </p>
</div>

<!-- TABLE OF CONTENTS -->
<details>
  <summary>Table of Contents</summary>
  <ol>
    <li>
      <a href="#about-the-project">About The Project</a>
      <ul>
        <li><a href="#features">Features</a></li>
        <li><a href="#built-with">Built With</a></li>
      </ul>
    </li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#roadmap">Roadmap</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#disclaimer">Disclaimer</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

<!-- ABOUT THE PROJECT -->
## About The Project

**OnyrAP** is a comprehensive anonymization toolkit designed for Linux systems that routes all your traffic through the Tor network while implementing multiple layers of privacy protection. It goes beyond simple Tor routing by randomizing system identities, hardening network configurations, and cleaning forensic traces.

### Why OnyrAP?

* **Complete Anonymization**: Routes all TCP traffic through Tor with DNS leak prevention
* **System Hardening**: Automatically disables risky services and applies secure kernel parameters
* **Identity Randomization**: Changes MAC address and hostname to prevent tracking
* **Killswitch Protection**: Blocks all non-Tor traffic to prevent accidental leaks
* **Bridge Support**: Built-in support for Tor bridges (obfs4) to bypass censorship
* **Forensic Cleaning**: Deep cleaning of logs, caches, shell history, and temporary files
* **Beautiful UI**: Modern terminal interface powered by Rich library

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Features

#### 🔒 Core Anonymization
- **Transparent Tor Routing**: All TCP traffic automatically routed through Tor
- **DNS Leak Prevention**: DNS queries forced through Tor's DNSPort
- **IPv6 Blocking**: Complete IPv6 disable to prevent leaks
- **Killswitch**: Strict iptables rules that block all non-Tor traffic

#### 🌉 Bridge Support
- **Custom Bridges**: Configure your own obfs4 bridges
- **Default Bridges**: Automatic fallback to Tor Project's default bridges
- **Easy Configuration**: Simple menu-driven bridge setup

#### 🎭 Identity Protection
- **MAC Address Randomization**: Changes network interface MAC on each run
- **Hostname Randomization**: Generates random hostname to prevent identification
- **Automatic Restoration**: All changes reverted when stopping

#### 🛡️ System Hardening
- **Service Disabling**: Stops risky services (avahi, cups, bluetooth, snapd)
- **Sysctl Hardening**: Applies secure kernel parameters
  - Disables IPv6
  - Blocks ICMP (ping)
  - Disables TCP timestamps
  - Enables reverse path filtering
  - Blocks redirects

#### 🧹 Forensic Cleaning
- **Log Cleaning**: Removes system logs, journal logs, CUPS logs, Docker logs
- **Shell History**: Clears bash, zsh, fish history
- **Cache Cleaning**: Removes user caches and recently-used files
- **Temporary Files**: Safe deletion of old temp files
- **Browser Data**: Cleans Firefox history, cookies, and forms
- **Memory Cleaning**: Swap clearing and RAM cleanup

#### 💎 User Experience
- **Rich Terminal UI**: Beautiful panels, tables, and colors
- **Status Indicators**: Real-time Tor connection status
- **Error Handling**: Comprehensive error messages and logging
- **Automatic Cleanup**: All changes reverted on exit (Ctrl+C safe)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

### Built With

* [![Python][Python.org]][Python-url]
* [![Tor][Tor-badge]][Tor-url]
* [![Linux][Linux-badge]][Linux-url]
* [![Rich][Rich-badge]][Rich-url]

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- GETTING STARTED -->
## Getting Started

### Prerequisites

OnyrAP is designed for **Debian/Ubuntu-based Linux systems**. You need:

* **Root/Sudo access**
* **Python 3.x**
* **Git** (for cloning)

### Installation

1. Clone the repository
   ```sh
   git clone https://github.com/warden443/OnyrAP.git
   cd OnyrAP
   ```

2. Run the installer (as root)
   ```sh
   sudo chmod +x install.sh
   sudo ./install.sh
   ```

3. Select installation option
   ```
   1) Install Dependencies (Standard)
   2) Repair Permissions
   3) Verify Installation
   4) Exit
   ```

4. The installer will:
   - Install Tor, iptables, macchanger, obfs4proxy
   - Install Python dependencies (rich)
   - Set correct permissions
   - Verify installation

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- USAGE EXAMPLES -->
## Usage

### Starting OnyrAP

Run the main script with sudo:

```sh
sudo python3 main.py
```

### Menu Options

```
[ MENU ]
[1] Start Tor Routing (Standard)
[2] Start Tor Routing (with Bridges)
[3] Configure Bridges (Optional)
[4] Stop Tor Routing (Clean up)
[5] Check System Identity
[6] Clean Memory & Logs
[0] Exit
```

### Basic Workflow

1. **Start Anonymization**
   - Select option `[1]` for standard Tor routing
   - Or option `[2]` if you need bridges (censorship circumvention)

2. **Verify Your Identity**
   - Select option `[5]` to check your current IP and DNS
   - Confirm you're routing through Tor

3. **Stop When Done**
   - Select option `[4]` to cleanly stop and restore your system
   - Or press `Ctrl+C` (automatic cleanup)

### Advanced: Using Bridges

If Tor is blocked in your region:

1. Get bridges from [bridges.torproject.org](https://bridges.torproject.org/options)
2. Select option `[3]` - Configure Bridges
3. Paste your bridge lines (one per line)
4. Type `done` when finished
5. Start with option `[2]` - Start Tor Routing (with Bridges)

**Note**: If you don't configure custom bridges, OnyrAP will automatically use default Tor Project bridges.

### Cleaning Traces

Select option `[6]` to perform deep cleaning:
- System logs (syslog, auth, kern, etc.)
- Systemd journal
- Shell histories (bash, zsh, fish)
- Browser data (Firefox)
- Temporary files
- Swap memory

### ⚠️ Important Notes

#### Browser and Application Configuration

OnyrAP routes **system-level TCP traffic** through Tor transparently. However, some applications (especially browsers) may need additional configuration:

**🌐 Firefox / Chrome / Brave:**

To ensure your browser traffic goes through Tor, configure SOCKS5 proxy:

1. Open browser settings → Network Settings
2. Select "Manual proxy configuration"
3. Set SOCKS Host: `127.0.0.1`
4. Set Port: `9050`
5. Select "SOCKS v5"
6. Check "Proxy DNS when using SOCKS v5"

**Example (Firefox):**
```
Settings → Network Settings → Manual proxy configuration
SOCKS Host: 127.0.0.1
Port: 9050
☑ SOCKS v5
☑ Proxy DNS when using SOCKS v5
```

**🔥 Recommended: Use Tor Browser**

For maximum anonymity, use [Tor Browser](https://www.torproject.org/download/) instead of regular browsers. It's pre-configured with:
- Proper proxy settings
- Anti-fingerprinting measures
- NoScript protection
- HTTPS Everywhere

**📱 Other Applications:**

Applications that support SOCKS5 proxy (Telegram, qBittorrent, etc.):
- **SOCKS5 Proxy:** `127.0.0.1:9050`
- **HTTP Proxy (if needed):** `127.0.0.1:8118` (requires Privoxy)

**⚡ Command-line Tools:**

For CLI tools like `curl`, `wget`, use `torify` or `torsocks`:
```bash
torify curl https://check.torproject.org
torsocks wget https://example.com
```

**🚨 DNS Leaks:**

OnyrAP forces DNS through Tor at the system level, but always verify:
- Visit [https://dnsleaktest.com](https://dnsleaktest.com)
- Visit [https://check.torproject.org](https://check.torproject.org)
- Use option `[5]` in OnyrAP menu

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ROADMAP -->
## Roadmap

- [x] Transparent Tor routing
- [x] Killswitch implementation
- [x] MAC/Hostname randomization
- [x] Bridge support (obfs4)
- [x] System hardening
- [x] Forensic cleaning
- [x] Rich terminal UI
- [ ] GUI version (Electron/Qt)
- [ ] Whonix-style isolation
- [ ] VPN over Tor support
- [ ] Multi-language support
- [ ] Windows/macOS compatibility layer

See the [open issues](https://github.com/warden443/OnyrAP/issues) for a full list of proposed features (and known issues).

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- CONTRIBUTING -->
## Contributing

Contributions are what make the open source community such an amazing place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

If you have a suggestion that would make this better, please fork the repo and create a pull request. You can also simply open an issue with the tag "enhancement".

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- LICENSE -->
## License

Distributed under the MIT License. See `LICENSE` for more information.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- DISCLAIMER -->
## Disclaimer

⚠️ **IMPORTANT LEGAL NOTICE**

This tool is provided for **educational and research purposes only**. The developers assume **NO responsibility** for misuse or illegal activities.

**By using OnyrAP, you agree to:**
- Use it only on systems you own or have explicit permission to modify
- Comply with all applicable laws in your jurisdiction
- Understand that anonymity is not absolute
- Take full responsibility for your actions

**Security Notes:**
- No tool provides 100% anonymity
- Always verify your setup (check IP, DNS leaks)
- Use HTTPS/TLS for sensitive communications
- Consider using Tails OS or Whonix for maximum security
- Be aware of browser fingerprinting and other tracking methods

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- ACKNOWLEDGMENTS -->
## Acknowledgments

* [The Tor Project](https://www.torproject.org/) - For making anonymous communication possible
* [Rich](https://github.com/Textualize/rich) - Beautiful terminal formatting
* [macchanger](https://github.com/alobbs/macchanger) - MAC address spoofing
* [iptables](https://www.netfilter.org/) - Linux firewall
* [Best-README-Template](https://github.com/othneildrew/Best-README-Template) - This README structure
* All contributors and testers who helped improve this project

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[contributors-shield]: https://img.shields.io/github/contributors/warden443/OnyrAP.svg?style=for-the-badge
[contributors-url]: https://github.com/warden443/OnyrAP/graphs/contributors
[forks-shield]: https://img.shields.io/github/forks/warden443/OnyrAP.svg?style=for-the-badge
[forks-url]: https://github.com/warden443/OnyrAP/network/members
[stars-shield]: https://img.shields.io/github/stars/warden443/OnyrAP.svg?style=for-the-badge
[stars-url]: https://github.com/warden443/OnyrAP/stargazers
[issues-shield]: https://img.shields.io/github/issues/warden443/OnyrAP.svg?style=for-the-badge
[issues-url]: https://github.com/warden443/OnyrAP/issues
[license-shield]: https://img.shields.io/github/license/warden443/OnyrAP.svg?style=for-the-badge
[license-url]: https://github.com/warden443/OnyrAP/blob/master/LICENSE

[Python.org]: https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white
[Python-url]: https://www.python.org/
[Tor-badge]: https://img.shields.io/badge/Tor-7D4698?style=for-the-badge&logo=tor-project&logoColor=white
[Tor-url]: https://www.torproject.org/
[Linux-badge]: https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black
[Linux-url]: https://www.linux.org/
[Rich-badge]: https://img.shields.io/badge/Rich-009485?style=for-the-badge&logo=python&logoColor=white
[Rich-url]: https://github.com/Textualize/rich
