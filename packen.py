"""Erzeugt die veröffentlichbare HTML-Datei lokal."""
import argparse
import base64
import getpass
import hashlib
import json
import os
import unicodedata
from PIL import Image
from pathlib import Path
from urllib.parse import urlsplit
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def b64(value):
    return base64.b64encode(value).decode("ascii")

def pack(image, password, endpoint="", token="", heading="Dein Puzzle", edition=""):
    data = image.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ValueError("Ein PNG- oder JPEG-Bild wird benötigt.")
    if len(data) > 12_000_000:
        raise ValueError("Bitte ein Bild unter 12 MB wählen.")
    if endpoint and (urlsplit(endpoint).scheme != "https" or not urlsplit(endpoint).hostname):
        raise ValueError("Für den Versand wird eine HTTPS-Adresse benötigt.")
    password = unicodedata.normalize("NFC", password.strip()).lower()
    if not password:
        raise ValueError("Bitte eine Rätselantwort eingeben.")
    salt, iv = os.urandom(16), os.urandom(12)
    key = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000, 32)
    with Image.open(image) as picture:
        aspect = picture.width / picture.height
    payload = json.dumps(dict(image="data:"+mime+";base64,"+b64(data), endpoint=endpoint, token=token, heading=heading, edition=edition, aspect=aspect)).encode()
    ciphertext = AESGCM(key).encrypt(iv, payload, None)
    root = Path(__file__).resolve().parent
    page = (root / "vorlagen" / "spiel.html.in").read_text(encoding="utf-8")
    (root / "docs/index.html").write_text(page.replace("__VAULT__", json.dumps(dict(s=b64(salt), i=b64(iv), c=b64(ciphertext)))),encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bild", type=Path)
    args = parser.parse_args()
    password = getpass.getpass("Neues Codewort: ")
    if password != getpass.getpass("Codewort wiederholen: "):
        raise SystemExit("Die Eingaben unterscheiden sich.")
    endpoint = input("HTTPS-Adresse für die Abschlussmeldung, z. B. das ntfy-Thema oder das Relay (leer für Spiel ohne Versand): ").strip()
    token = getpass.getpass("Relay-Token (leer bei direktem Versand an ntfy): ") if endpoint else ""
    pack(args.bild, password, endpoint, token, input("Spieltitel: ") or "Dein Puzzle", input("Edition: "))
    print("docs/index.html ist fertig.")
