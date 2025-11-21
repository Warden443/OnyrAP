# Security Policy

## Supported Versions

We release patches for security vulnerabilities. Currently supported versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security vulnerability in OnyrAP, please send an email to the maintainer with:

1. **Description of the vulnerability**
2. **Steps to reproduce**
3. **Potential impact**
4. **Suggested fix (if any)**

You should receive a response within 48 hours. If the issue is confirmed, we will:

1. Release a patch as soon as possible
2. Credit you in the security advisory (unless you prefer to remain anonymous)
3. Notify users through GitHub Security Advisories

## Security Best Practices for Users

When using OnyrAP:

1. **Always verify your setup**
   - Check your IP: `curl https://check.torproject.org`
   - Verify DNS leaks
   - Test with browser fingerprinting tools

2. **Keep software updated**
   - Update OnyrAP regularly
   - Keep Tor updated
   - Update your system packages

3. **Use HTTPS**
   - Always use HTTPS/TLS for sensitive communications
   - Tor only encrypts the connection to the Tor network, not end-to-end

4. **Be aware of limitations**
   - No tool provides 100% anonymity
   - Browser fingerprinting can still identify you
   - Malware can bypass Tor
   - Your behavior can reveal your identity

5. **Consider using Tails or Whonix**
   - For maximum security, use dedicated privacy-focused operating systems
   - OnyrAP is a tool, not a complete solution

## Known Security Considerations

1. **Root Requirement**: OnyrAP requires root access to modify network settings. Only run on systems you trust.

2. **Backup Files**: OnyrAP creates temporary backup files in `/tmp`. These are cleaned on exit but could be recovered if the system crashes.

3. **Log Files**: Installation logs are stored in `/var/log/onyrap_install.log`. Consider deleting after installation.

4. **Service Disabling**: OnyrAP disables certain services. This may affect system functionality.

## Disclaimer

OnyrAP is provided "as is" without warranty. The developers are not responsible for misuse or any damages resulting from the use of this software. Use at your own risk and comply with all applicable laws.
