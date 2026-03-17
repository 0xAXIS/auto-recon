# auto-recon

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub stars](https://img.shields.io/github/stars/0xAXIS/auto-recon)](https://github.com/0xAXIS/auto-recon/stargazers)

Automated reconnaissance tool for penetration testing. Scans targets, detects services, and generates professional HTML reports.

## Features

- 🔍 **Port scanning** (SYN scan, service version detection)
- 🖥️ **OS detection** via Nmap fingerprints
- 📊 **HTML report generation** with executive summary
- ⚡ **Fast and efficient** (parallel scanning)
- 🛡️ **Ethical hacking** oriented

## Installation

```bash
# Clone the repository
git clone https://github.com/0xAXIS/auto-recon.git
cd auto-recon

# Install dependencies (Nmap required)
sudo apt update
sudo apt install nmap -y

# Make script executable
chmod +x auto_recon.py

Usage
Basic scan:

bash
python3 auto_recon.py -t 192.168.1.1 -p 1-1000 -o scan_result
Scan with default ports (1-1000):

bash
python3 auto_recon.py -t 192.168.1.1 -o scan_result
Example Output
The tool generates a beautiful HTML report with:

Executive summary (open ports, OS detection, scan date)

Target information (IP, hostname)

Detailed port listing with service versions

Security recommendations

View the report:

bash
firefox scan_result.html
Sample Report
Here's an example report from a Metasploitable 2 target:

https://via.placeholder.com/800x400?text=Report+Preview

Requirements
Python 3.8+

Nmap installed

VirtualBox (for lab testing)

Author
0xAXIS
Security Researcher | HTB Top 1% target | OSCP (in progress)
GitHub

License
MIT License - feel free to use, modify, and distribute.

Disclaimer
This tool is for educational and ethical testing purposes only. Use only on systems you own or have explicit permission to test.
