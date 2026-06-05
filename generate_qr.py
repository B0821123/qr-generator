import os
import re
import shutil
import struct
import sys
import zlib
from datetime import datetime


def app_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_dir():
    if hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return app_base_dir()


BASE_DIR = app_base_dir()
VENDOR_DIR = os.path.join(resource_dir(), "vendor")
if VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

from qrcodegen import QrCode  # noqa: E402


BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


def png_chunk(kind, data):
    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    )


def write_png(path, qr, scale=16, border=4):
    size = qr.get_size()
    pixel_size = (size + border * 2) * scale
    rows = []

    for y in range(pixel_size):
        module_y = y // scale - border
        row = bytearray()
        for x in range(pixel_size):
            module_x = x // scale - border
            is_dark = qr.get_module(module_x, module_y)
            row.extend(BLACK if is_dark else WHITE)
        rows.append(b"\x00" + bytes(row))

    raw = b"".join(rows)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", struct.pack(">IIBBBBB", pixel_size, pixel_size, 8, 2, 0, 0, 0))
    png += png_chunk(b"IDAT", zlib.compress(raw, 9))
    png += png_chunk(b"IEND", b"")

    with open(path, "wb") as file:
        file.write(png)


def write_svg(path, qr, border=4):
    size = qr.get_size()
    viewbox_size = size + border * 2
    moves = []

    for y in range(size):
        for x in range(size):
            if qr.get_module(x, y):
                moves.append(f"M{x + border},{y + border}h1v1h-1z")

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {viewbox_size} {viewbox_size}" '
        'role="img" aria-label="QR Code">'
        '<rect width="100%" height="100%" fill="#fff"/>'
        f'<path fill="#000" d="{" ".join(moves)}"/></svg>'
    )

    with open(path, "w", encoding="utf-8") as file:
        file.write(svg)


def make_slug(text):
    slug = re.sub(r"^https?://", "", text.strip(), flags=re.IGNORECASE)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", slug).strip("-").lower()
    return slug[:48] or "qr-code"


def normalize_input(text):
    value = text.strip()
    if not value:
        raise ValueError("URL is empty.")
    return value


def main():
    text = normalize_input(sys.argv[1]) if len(sys.argv) >= 2 else normalize_input(
        input("Enter URL and press Enter: ")
    )

    qr = QrCode.encode_text(text, QrCode.Ecc.MEDIUM)

    output_dir = os.path.join(BASE_DIR, "output")
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = f"{make_slug(text)}-{timestamp}"
    png_path = os.path.join(output_dir, f"{filename}.png")
    svg_path = os.path.join(output_dir, f"{filename}.svg")

    write_png(png_path, qr)
    write_svg(svg_path, qr)

    latest_png_path = os.path.join(output_dir, "latest-qr.png")
    latest_svg_path = os.path.join(output_dir, "latest-qr.svg")
    shutil.copyfile(png_path, latest_png_path)
    shutil.copyfile(svg_path, latest_svg_path)

    print("Generated QR Code files:")
    print(os.path.relpath(png_path, BASE_DIR))
    print(os.path.relpath(svg_path, BASE_DIR))
    print(os.path.relpath(latest_png_path, BASE_DIR))
    print(os.path.relpath(latest_svg_path, BASE_DIR))
    print(f"QR version: {qr.get_version()}, size: {qr.get_size()} x {qr.get_size()} modules")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
