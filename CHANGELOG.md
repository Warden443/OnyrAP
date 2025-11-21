# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-11-20

### Added
- Initial release of OnyrAP
- Transparent Tor routing for all TCP traffic
- DNS leak prevention via Tor DNSPort
- Killswitch implementation using iptables
- MAC address randomization
- Hostname randomization
- System hardening (service disabling + sysctl tuning)
- Tor bridge support (obfs4)
- Default bridge fallback
- Forensic cleaning (logs, cache, history, temp files)
- Rich terminal UI with panels and tables
- Interactive menu system
- Automatic backup and restore of system state
- IPv6 blocking
- ICMP blocking
- TCP timestamp disabling
- Comprehensive error handling
- Installation script with verification
- Firefox data cleaning
- Docker log truncation
- Systemd journal cleaning
- Shell history cleaning (bash, zsh, fish)
- Swap memory clearing

### Security
- Strict iptables rules to prevent leaks
- Kernel parameter hardening
- Service isolation (avahi, cups, bluetooth, snapd)
- Reverse path filtering
- Redirect blocking

### Documentation
- Comprehensive README.md
- Installation guide
- Usage examples
- Feature documentation
- Contributing guidelines
- MIT License with disclaimer

## [Unreleased]

### Planned
- GUI version (Electron/Qt)
- Whonix-style isolation
- VPN over Tor support
- Multi-language support
- Windows/macOS compatibility
- Advanced fingerprinting protection
- Automated testing suite
- Docker container version
