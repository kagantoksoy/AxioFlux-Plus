from __future__ import annotations

import os
import struct
import zlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_DIR = os.path.join(BASE_DIR, "ui")
ICO_PATH = os.path.join(UI_DIR, "AxioFlux.ico")


def _blend_px(buf: bytearray, size: int, x: int, y: int, r: int, g: int, b: int, a: int) -> None:
    if not (0 <= x < size and 0 <= y < size) or a <= 0:
        return
    idx = (y * size + x) * 4
    src_a = a / 255.0
    dst_a = buf[idx + 3] / 255.0
    out_a = src_a + dst_a * (1.0 - src_a)
    if out_a <= 1e-6:
        return
    dst_r = buf[idx]
    dst_g = buf[idx + 1]
    dst_b = buf[idx + 2]
    out_r = int(round((r * src_a + dst_r * dst_a * (1.0 - src_a)) / out_a))
    out_g = int(round((g * src_a + dst_g * dst_a * (1.0 - src_a)) / out_a))
    out_b = int(round((b * src_a + dst_b * dst_a * (1.0 - src_a)) / out_a))
    buf[idx] = max(0, min(255, out_r))
    buf[idx + 1] = max(0, min(255, out_g))
    buf[idx + 2] = max(0, min(255, out_b))
    buf[idx + 3] = max(0, min(255, int(round(out_a * 255.0))))


def _render_rgba(size: int) -> bytearray:
    """Renders a layered AxioFlux+ hull + tulip + turquoise/crimson emblem into raw RGBA pixels."""
    buf = bytearray(size * size * 4)
    cx = (size - 1) / 2.0
    cy = (size - 1) / 2.0
    corner_r = size * 0.24
    half = size * 0.46

    # Rounded medallion background (warm cream with turquoise/crimson border)
    for y in range(size):
        for x in range(size):
            dx = max(abs(x - cx) - (half - corner_r), 0.0)
            dy = max(abs(y - cy) - (half - corner_r), 0.0)
            outside_dist = (dx * dx + dy * dy) ** 0.5 - corner_r
            if outside_dist <= 0.0:
                if outside_dist >= -max(1.6, size * 0.045):
                    _blend_px(buf, size, x, y, 15, 118, 110, 255)
                else:
                    _blend_px(buf, size, x, y, 255, 252, 246, 255)

    # Mast & vertical axis in turquoise
    mast_x0 = int(round(cx - max(1.0, size * 0.025)))
    mast_x1 = int(round(cx + max(1.0, size * 0.025)))
    mast_y0 = int(round(cy - size * 0.24))
    mast_y1 = int(round(cy + size * 0.14))
    for y in range(mast_y0, mast_y1 + 1):
        for x in range(mast_x0, mast_x1 + 1):
            _blend_px(buf, size, x, y, 15, 118, 110, 255)

    # AxioFlux+ hull (lower trapezoidal/curved vessel base in turquoise & deep teal)
    hull_top_y = cy + size * 0.12
    hull_bot_y = cy + size * 0.30
    for y in range(int(hull_top_y), int(hull_bot_y) + 1):
        t = (y - hull_top_y) / max(1.0, hull_bot_y - hull_top_y)
        half_span = (0.34 - 0.08 * t) * size
        for x in range(int(cx - half_span), int(cx + half_span) + 1):
            if t < 0.22:
                _blend_px(buf, size, x, y, 184, 41, 47, 235)
            else:
                _blend_px(buf, size, x, y, 15, 118, 110, 255)

    # Tulip petals above mast in crimson & turquoise
    for y in range(int(cy - size * 0.34), int(cy + size * 0.04)):
        for x in range(int(cx - size * 0.28), int(cx + size * 0.28)):
            nx = (x - cx) / max(1.0, size * 0.22)
            ny = (y - (cy - size * 0.13)) / max(1.0, size * 0.21)
            in_bulb = (nx * nx) + (ny * ny * 1.12) <= 1.0 and y <= cy + size * 0.02
            notch = (y < cy - size * 0.19) and (abs(abs(nx) - 0.44) < 0.15)
            if in_bulb and not notch:
                if abs(nx) < 0.24:
                    _blend_px(buf, size, x, y, 15, 118, 110, 255)
                elif nx < 0:
                    _blend_px(buf, size, x, y, 184, 41, 47, 255)
                else:
                    _blend_px(buf, size, x, y, 147, 29, 34, 255)

    return buf


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def _encode_png(size: int, rgba: bytearray) -> bytes:
    raw_rows = bytearray()
    stride = size * 4
    for y in range(size):
        raw_rows.append(0)
        start = y * stride
        raw_rows.extend(rgba[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def build_ico(output_path: str = ICO_PATH) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    sizes = [16, 32, 48, 256]
    png_blobs = [_encode_png(s, _render_rgba(s)) for s in sizes]

    header = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries = bytearray()
    for s, blob in zip(sizes, png_blobs):
        w_byte = 0 if s >= 256 else s
        h_byte = 0 if s >= 256 else s
        entries.extend(struct.pack("<BBBBHHII", w_byte, h_byte, 0, 0, 1, 32, len(blob), offset))
        offset += len(blob)

    with open(output_path, "wb") as f:
        f.write(header)
        f.write(entries)
        for blob in png_blobs:
            f.write(blob)

    return output_path


if __name__ == "__main__":
    path = build_ico()
    print(f"Generated AxioFlux+ icon: {path}")