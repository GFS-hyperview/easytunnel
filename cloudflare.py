import os
import re
import requests
import subprocess
import sys
import threading
import time
import qrcode
from urllib.parse import quote

CLOUDFLARED_URL = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
CLOUDFLARED_EXE = "cloudflared.exe"
URL_REGEX = re.compile(r"https://[a-zA-Z0-9\-]+\.trycloudflare\.com")


def download_cloudflared():
    print("[*] Lade cloudflared herunter...")
    response = requests.get(CLOUDFLARED_URL, stream=True)

    if response.status_code != 200:
        print("[!] Fehler beim Download")
        sys.exit(1)

    with open(CLOUDFLARED_EXE, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print("[+] cloudflared heruntergeladen")


def ensure_cloudflared():
    if not os.path.isfile(CLOUDFLARED_EXE):
        download_cloudflared()
    else:
        print("[+] cloudflared gefunden")


def start_tunnel(port):
    print(f"[*] Starte Tunnel auf Port {port}...")

    process = subprocess.Popen(
        [CLOUDFLARED_EXE, "tunnel", "--url", f"http://localhost:{port}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    return process


def extract_url(process):
    for line in process.stdout:
        print(line, end="")

        match = URL_REGEX.search(line)
        if match:
            return match.group(0)

    return None


def generate_qr(url):
    share_url = f"https://share.doctor-versum.me/text?content={quote(url)}"

    qr = qrcode.QRCode(border=1)
    qr.add_data(share_url)
    qr.make(fit=True)
    qr.print_ascii(invert=True)
    print(f"\n[+] Share-Link: {share_url}\n\n------------------------------------\n")

    qr_direct = qrcode.QRCode(border=1)
    qr_direct.add_data(url)
    qr_direct.make(fit=True)
    qr_direct.print_ascii(invert=True)
    print(f"\n[+] Direkter Link: {url}\n")


def main():
    ensure_cloudflared()

    port = input("Welcher lokale Port soll exposed werden? (z.B. 3000): ").strip()

    if not port.isdigit():
        print("[!] Ungültiger Port")
        sys.exit(1)

    process = start_tunnel(port)

    print("[*] Warte auf Tunnel-URL...\n")
    url = extract_url(process)

    if url:
        print(f"\n[+] Tunnel URL: {url}")
        generate_qr(url)
    else:
        print("[!] Konnte keine URL finden")

    try:
        process.wait()
    except KeyboardInterrupt:
        print("\n[*] Beende Tunnel...")
        process.terminate()


if __name__ == "__main__":
    main()