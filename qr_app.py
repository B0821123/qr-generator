import os
import re
import struct
import sys
import tkinter as tk
import zlib
from datetime import datetime
from tkinter import filedialog, messagebox, ttk


def app_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_dir():
    if hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return app_base_dir()


vendor_dir = os.path.join(resource_dir(), "vendor")
if vendor_dir not in sys.path:
    sys.path.insert(0, vendor_dir)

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
            row.extend(BLACK if qr.get_module(module_x, module_y) else WHITE)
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


class QrGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QR Code Generator")
        self.geometry("560x320")
        self.minsize(520, 300)

        default_output = os.path.join(app_base_dir(), "output")
        self.url_var = tk.StringVar()
        self.output_var = tk.StringVar(value=default_output)
        self.status_var = tk.StringVar(value="Ready")

        self.configure(bg="#f8fafc")
        self.create_widgets()

    def create_widgets(self):
        container = ttk.Frame(self, padding=22)
        container.pack(fill="both", expand=True)

        title = ttk.Label(container, text="QR Code Generator", font=("Segoe UI", 18, "bold"))
        title.pack(anchor="w")

        url_label = ttk.Label(container, text="URL")
        url_label.pack(anchor="w", pady=(18, 4))
        url_entry = ttk.Entry(container, textvariable=self.url_var)
        url_entry.pack(fill="x")
        url_entry.focus_set()

        output_label = ttk.Label(container, text="Output folder")
        output_label.pack(anchor="w", pady=(16, 4))
        output_row = ttk.Frame(container)
        output_row.pack(fill="x")
        output_entry = ttk.Entry(output_row, textvariable=self.output_var)
        output_entry.pack(side="left", fill="x", expand=True)
        browse_button = ttk.Button(output_row, text="Browse", command=self.choose_output_folder)
        browse_button.pack(side="left", padx=(8, 0))

        actions = ttk.Frame(container)
        actions.pack(fill="x", pady=(22, 10))
        generate_button = ttk.Button(actions, text="Generate QR Code", command=self.generate)
        generate_button.pack(side="left")

        status = ttk.Label(container, textvariable=self.status_var, foreground="#334155")
        status.pack(anchor="w", pady=(8, 0))

        self.bind("<Return>", lambda _event: self.generate())

    def choose_output_folder(self):
        folder = filedialog.askdirectory(initialdir=self.output_var.get() or app_base_dir())
        if folder:
            self.output_var.set(folder)

    def generate(self):
        url = self.url_var.get().strip()
        output_dir = self.output_var.get().strip()

        if not url:
            messagebox.showerror("Missing URL", "Please enter a URL.")
            return
        if not output_dir:
            messagebox.showerror("Missing Output Folder", "Please choose an output folder.")
            return

        try:
            os.makedirs(output_dir, exist_ok=True)
            qr = QrCode.encode_text(url, QrCode.Ecc.MEDIUM)
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            filename = f"{make_slug(url)}-{timestamp}"
            png_path = os.path.join(output_dir, f"{filename}.png")
            svg_path = os.path.join(output_dir, f"{filename}.svg")
            latest_png = os.path.join(output_dir, "latest-qr.png")
            latest_svg = os.path.join(output_dir, "latest-qr.svg")

            write_png(png_path, qr)
            write_svg(svg_path, qr)
            write_png(latest_png, qr)
            write_svg(latest_svg, qr)

            self.status_var.set(f"Generated: {os.path.basename(png_path)}")
            messagebox.showinfo(
                "QR Code Generated",
                "Files created successfully:\n\n"
                f"{png_path}\n"
                f"{svg_path}\n\n"
                "Latest copies:\n"
                f"{latest_png}\n"
                f"{latest_svg}",
            )
        except Exception as exc:
            messagebox.showerror("Generation Failed", str(exc))


if __name__ == "__main__":
    QrGeneratorApp().mainloop()
