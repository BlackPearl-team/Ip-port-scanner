🏴 BLACK PEARL PORT SCANNER

A Python-based TCP Port Scanner with Minecraft Java Server Detection.

"Python" (https://img.shields.io/badge/Python-3.x-blue?logo=python)
"Platform" (https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)
"License" (https://img.shields.io/badge/License-MIT-green)
"Version" (https://img.shields.io/badge/Version-3.0-red)

---

🔥 Overview

BLACK PEARL PORT SCANNER is a Python network-scanning project designed to identify open TCP ports and detect Minecraft Java servers.

It provides basic network information, Minecraft server details, and TXT scan reports.

✨ Features

- 🔍 TCP port scanning (1–65535)
- 🌐 IP address and domain resolution
- 📍 Approximate IP geolocation
- 🟢 Open TCP port detection
- ⛏️ Minecraft Java server detection
- 🎮 Minecraft version and protocol detection
- 📝 Server MOTD extraction
- 👥 Online and maximum player information
- 🧩 Publicly advertised mod information
- 📄 Automatic TXT report generation
- ⚡ Multithreaded scanning

🛠️ Requirements

- Python 3.8 or newer
- Internet connection for public IP geolocation
- No external Python packages required

🖥️ Usage

1. Launch the program.
2. Enter the target IP address or domain.
3. Confirm that you have permission to scan the target.
4. Wait for the TCP scan to finish.
5. Review open ports and Minecraft server information.
6. Save the report if needed.

⛏️ Minecraft Detection

The scanner checks open TCP ports for Minecraft Java Server Status responses.

When available, it can display:

- Server version
- Protocol number
- MOTD
- Online players
- Maximum players
- Publicly advertised mod information

Note: Private mod lists and hidden server information cannot be retrieved through the standard status protocol.

⚠️ Limitations

- Scans TCP ports only; UDP is not supported.
- Minecraft Java status detection depends on the server responding to status requests.
- Geolocation is approximate and may be unavailable for private IP addresses.
- Custom firewalls and network restrictions can affect scan results.
- A failed Minecraft status response does not prove that a port is not running Minecraft.

🔐 Responsible Use

This project is intended for educational purposes and authorized network administration.

Only scan systems you own or have explicit permission to test.

Im not responsible for unauthorized use or misuse of this software.
