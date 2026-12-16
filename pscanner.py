
import socket
import json
import os
import ipaddress
import urllib.request
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==========================================
# BLACK PEARL PORT SCANNER v3.0
# Developer: Alireza
# ==========================================

PORT_START = 1
PORT_END = 65535
WORKERS = 64
TIMEOUT = 0.5

R = "\033[91m"
G = "\033[92m"
Y = "\033[93m"
C = "\033[96m"
W = "\033[97m"
RESET = "\033[0m"


def header():
    print(C + "=" * 55)
    print("          BLACK PEARL PORT SCANNER")
    print("                    v3.0")
    print("               Developer: Alireza")
    print("=" * 55 + RESET)


# ==========================================
# RESOLVE TARGET
# ==========================================

def resolve_target(host):
    try:
        return socket.gethostbyname(host)
    except socket.gaierror:
        return None


# ==========================================
# IP LOCATION
# ==========================================

def get_location(ip):
    try:
        if not ipaddress.ip_address(ip).is_global:
            return {"Location": "Private / Local IP"}

        url = (
            "http://ip-api.com/json/" + ip +
            "?fields=status,country,regionName,city,isp,org"
        )

        req = urllib.request.Request(
            url,
            headers={"User-Agent": "BlackPearlScanner"}
        )

        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())

        if data.get("status") != "success":
            return None

        return {
            "Country": data.get("country"),
            "Region": data.get("regionName"),
            "City": data.get("city"),
            "ISP": data.get("isp"),
            "Organization": data.get("org")
        }

    except Exception:
        return None


# ==========================================
# TCP PORT CHECK
# ==========================================

def check_port(ip, port):
    try:
        with socket.create_connection(
            (ip, port), timeout=TIMEOUT
        ):
            return port, True
    except OSError:
        return port, False


# ==========================================
# MINECRAFT VARINT
# ==========================================

def encode_varint(value):
    value &= 0xFFFFFFFF
    result = bytearray()

    while True:
        byte = value & 0x7F
        value >>= 7

        if value:
            byte |= 0x80

        result.append(byte)

        if not value:
            break

    return bytes(result)


def read_varint(sock):
    result = 0

    for i in range(5):
        data = sock.recv(1)

        if not data:
            raise ConnectionError("Connection closed")

        byte = data[0]
        result |= (byte & 0x7F) << (7 * i)

        if not byte & 0x80:
            return result

    raise ValueError("Invalid VarInt")


def read_exact(sock, length):
    data = bytearray()

    while len(data) < length:
        chunk = sock.recv(length - len(data))

        if not chunk:
            raise ConnectionError("Connection closed")

        data.extend(chunk)

    return bytes(data)


def encode_string(value):
    data = value.encode("utf-8")
    return encode_varint(len(data)) + data


# ==========================================
# MINECRAFT JAVA STATUS DETECTION
# ==========================================

def minecraft_status(host, ip, port):
    try:
        with socket.create_connection(
            (ip, port), timeout=2
        ) as sock:

            sock.settimeout(2)

            handshake = (
                encode_varint(0) +
                encode_varint(-1) +
                encode_string(host) +
                port.to_bytes(2, "big") +
                encode_varint(1)
            )

            sock.sendall(
                encode_varint(len(handshake)) + handshake
            )

            request = encode_varint(0)

            sock.sendall(
                encode_varint(len(request)) + request
            )

            packet_length = read_varint(sock)

            if packet_length > 1024 * 1024:
                return None

            packet_id = read_varint(sock)

            if packet_id != 0:
                return None

            json_length = read_varint(sock)

            if json_length > packet_length:
                return None

            raw = read_exact(sock, json_length)

            return json.loads(raw.decode("utf-8"))

    except Exception:
        return None


# ==========================================
# MOTD PARSER
# ==========================================

def parse_motd(value):
    if isinstance(value, str):
        return value

    if isinstance(value, list):
        return "".join(parse_motd(x) for x in value)

    if isinstance(value, dict):
        text = value.get("text", "")
        if not isinstance(text, str):
            text = ""

        return text + parse_motd(value.get("extra", []))

    return ""


# ==========================================
# MINECRAFT DISPLAY
# ==========================================

def show_minecraft(info):
    version = info.get("version", {})
    players = info.get("players", {})

    print(G + "\n[+] MINECRAFT JAVA SERVER DETECTED!" + RESET)
    print("[+] Version:", version.get("name", "Unknown"))
    print("[+] Protocol:", version.get("protocol", "Unknown"))
    print("[+] MOTD:", parse_motd(info.get("description", {})))
    print("[+] Players:", players.get("online", "?"))
    print("[+] Max Players:", players.get("max", "?"))

    sample = players.get("sample", [])

    if sample:
        print("[+] Public Player Sample:")
        for player in sample:
            print("    -", player.get("name", "Unknown"))

    modinfo = info.get("modinfo")

    if modinfo:
        print("[+] Mod Loader:", modinfo.get("type", "Unknown"))

        for mod in modinfo.get("modList", []):
            print(
                "    -",
                mod.get("modid", "Unknown"),
                mod.get("version", "")
            )

    else:
        print(Y + "[-] Public mod list not advertised." + RESET)

    if info.get("forgeData"):
        print("[+] Forge Data:")
        print(json.dumps(
            info["forgeData"],
            indent=2,
            ensure_ascii=False
        ))


# ==========================================
# SAVE REPORT
# ==========================================

def save_report(report):
    os.makedirs("reports", exist_ok=True)

    filename = datetime.now().strftime(
        "reports/blackpearl_%Y%m%d_%H%M%S.txt"
    )

    with open(filename, "w", encoding="utf-8") as file:
        file.write("BLACK PEARL PORT SCANNER v3.0\n")
        file.write("=" * 55 + "\n\n")

        file.write("Target: " + report["target"] + "\n")
        file.write("IP: " + report["ip"] + "\n\n")

        file.write("OPEN PORTS\n")
        file.write("-" * 30 + "\n")

        for port in report["open_ports"]:
            file.write(str(port) + "\n")

        file.write("\nMINECRAFT SERVERS\n")
        file.write("-" * 30 + "\n")

        for server in report["minecraft"]:
            file.write(
                json.dumps(server, indent=2, ensure_ascii=False)
                + "\n"
            )

        file.write("\nIP LOCATION\n")
        file.write(
            json.dumps(
                report["location"],
                indent=2,
                ensure_ascii=False
            )
        )

    return filename


# ==========================================
# MAIN SCANNER
# ==========================================

def main():
    header()

    print(Y + "[!] Only scan systems you own or have permission to test." + RESET)

    host = input("\n[?] Target IP / Domain: ").strip()

    if not host:
        print(R + "[!] Empty target." + RESET)
        return

    print("\n[?] Confirm you have permission to scan this target.")
    confirm = input("Type YES to continue: ").strip()

    if confirm != "YES":
        print(R + "[!] Scan cancelled." + RESET)
        return

    ip = resolve_target(host)

    if not ip:
        print(R + "[!] Could not resolve target." + RESET)
        return

    print(C + "\n" + "=" * 55 + RESET)
    print("[+] Target:", host)
    print("[+] IP:", ip)
    print("[+] TCP Ports:", PORT_START, "-", PORT_END)
    print("[+] Workers:", WORKERS)

    print(Y + "\n[*] Getting approximate IP location..." + RESET)

    location = get_location(ip)

    if location:
        for key, value in location.items():
            print(f"[+] {key}: {value}")
    else:
        print("[-] Location unavailable.")

    print(Y + "\n[*] Starting TCP port scan..." + RESET)

    open_ports = []

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = {
            executor.submit(check_port, ip, port): port
            for port in range(PORT_START, PORT_END + 1)
        }

        completed = 0

        for future in as_completed(futures):
            completed += 1

            try:
                port, is_open = future.result()

                if is_open:
                    open_ports.append(port)
                    print(G + f"[OPEN] TCP {port}" + RESET)

            except Exception:
                pass

            if completed % 5000 == 0:
                print(
                    C + f"[*] Progress: {completed}/65535" + RESET
                )

    open_ports.sort()

    print(C + "\n" + "=" * 55 + RESET)
    print(G + f"[+] Scan completed. Open ports: {len(open_ports)}" + RESET)

    if not open_ports:
        print(Y + "[-] No open TCP ports found." + RESET)

    # ======================================
    # CHECK OPEN PORTS FOR MINECRAFT
    # ======================================

    minecraft_servers = []

    if open_ports:
        print(Y + "\n[*] Checking open ports for Minecraft Java..." + RESET)

        for port in open_ports:
            print(f"[*] Checking TCP {port} ...")

            info = minecraft_status(host, ip, port)

            if info:
                show_minecraft(info)

                minecraft_servers.append({
                    "port": port,
                    "version": info.get("version", {}),
                    "description": parse_motd(
                        info.get("description", {})
                    ),
                    "players": info.get("players", {}),
                    "modinfo": info.get("modinfo"),
                    "forgeData": info.get("forgeData")
                })

    # ======================================
    # SUMMARY
    # ======================================

    print(C + "\n" + "=" * 55 + RESET)
    print("             SCAN SUMMARY")
    print("=" * 55)

    print("[+] Target:", host)
    print("[+] IP:", ip)
    print("[+] Open TCP Ports:", len(open_ports))
    print("[+] Minecraft Servers:", len(minecraft_servers))

    if minecraft_servers:
        for server in minecraft_servers:
            print(
                G + "[+] Minecraft found on port "
                + str(server["port"]) + RESET
            )
    else:
        print(Y + "[-] No Minecraft Java status response found." + RESET)

    report = {
        "target": host,
        "ip": ip,
        "open_ports": open_ports,
        "minecraft": minecraft_servers,
        "location": location,
        "date": datetime.now().isoformat()
    }

    answer = input("\n[?] Save report? (y/n): ").lower()

    if answer == "y":
        filename = save_report(report)
        print(G + "[+] Report saved:", filename, RESET)

    print(C + "\nBLACK PEARL SCAN FINISHED." + RESET)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(R + "\n[!] Scan interrupted." + RESET)