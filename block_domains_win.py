"""
Credit: https://github.com/cheekupie-sh
(Optional) Windows helper script for blocking management domains.
"""

import ctypes
import socket
import subprocess
import sys

CREDIT = "Credit: github.com/cheekupie-sh"

DOMAINS = [
    "airtel.in",
    "airtelxstream.in",
    "xstream.in",
    "airtelbroadband.in",
    "airteldigitaltv.in",
    "wynk.in",
    "airtelxstreamota.com",
    "airtel.tv",
    "conviva.com",
    "icxdc",
    "streamready.in",
    "airtel.com",
]

HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
START_TAG = "# >>> AIRTEL_BLOCK_START"
END_TAG = "# <<< AIRTEL_BLOCK_END"


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def update_hosts(enable: bool) -> None:
    with open(HOSTS_PATH, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    if START_TAG in content and END_TAG in content:
        pre = content.split(START_TAG)[0]
        post = content.split(END_TAG)[1]
        content = (pre + post).strip() + "\n"

    if enable:
        lines = [START_TAG]
        for d in DOMAINS:
            lines.append(f"0.0.0.0 {d}")
            lines.append(f"0.0.0.0 www.{d}")
        lines.append(END_TAG)
        block = "\n".join(lines) + "\n"
        content = (content.rstrip() + "\n\n" + block) if content.strip() else block

    with open(HOSTS_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def set_adapter_dns(interface_alias: str, primary: str, secondary: str) -> None:
    cmd = [
        "powershell",
        "-NoProfile",
        "-Command",
        f"Set-DnsClientServerAddress -InterfaceAlias '{interface_alias}' -ServerAddresses ('{primary}','{secondary}')",
    ]
    subprocess.run(cmd, check=False)


def flush_dns() -> None:
    subprocess.run(["ipconfig", "/flushdns"], check=False)


def run_sinkhole(listen_ip: str = "0.0.0.0", upstream: str = "1.1.1.1") -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((listen_ip, 53))
    print(f"[{CREDIT}] DNS sinkhole listening on {listen_ip}:53 -> upstream {upstream}")
    blocked = {d.encode() for d in DOMAINS}
    while True:
        data, addr = sock.recvfrom(512)
        if len(data) < 12:
            continue
        i, labels = 12, []
        while i < len(data) and data[i] != 0:
            ln = data[i]
            labels.append(data[i + 1 : i + 1 + ln])
            i += 1 + ln
        qname = b".".join(labels).lower()
        if any(qname == b or qname.endswith(b"." + b) for b in blocked):
            hdr = data[:2] + b"\x81\x83" + data[4:6] + b"\x00\x00\x00\x00\x00\x00"
            sock.sendto(hdr + data[12:], addr)
        else:
            try:
                up = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                up.settimeout(2)
                up.sendto(data, (upstream, 53))
                resp, _ = up.recvfrom(512)
                up.close()
                sock.sendto(resp, addr)
            except Exception:
                pass


def main() -> None:
    print(f"[{CREDIT}] Airtel Domain Blocker")
    if not is_admin():
        print("Run this script as Administrator.")
        sys.exit(1)

    args = set(sys.argv[1:])
    if "--undo" in args:
        update_hosts(False)
        flush_dns()
        print(f"Removed hosts block & flushed DNS. ({CREDIT})")
        return

    update_hosts(True)
    for arg in list(args):
        if arg.startswith("--dns="):
            dns_ip = arg.split("=", 1)[1]
            iface = next((a.split("=", 1)[1] for a in args if a.startswith("--iface=")), "Wi-Fi")
            set_adapter_dns(iface, dns_ip, dns_ip)
    flush_dns()
    print(f"Updated hosts & flushed DNS. ({CREDIT})")

    if "--sinkhole" in args:
        run_sinkhole()


if __name__ == "__main__":
    main()