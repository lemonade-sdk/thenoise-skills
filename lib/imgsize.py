"""Minimal image canvas probe (no deps): size from PNG/JPEG/WebP headers."""
import struct

def image_size(path):
    """(width, height) or None if the format is not one we can probe.

    Used for canvas precedence: a user-supplied first frame or edit input
    answers the size question in pixels, ahead of profile and recipe."""
    try:
        with open(path, "rb") as f:
            head = f.read(64)
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", head[16:24])
        return w, h
    if head[:2] == b"\xff\xd8":  # JPEG: walk segments to a SOF
        try:
            with open(path, "rb") as f:
                f.read(2)
                while f.read(1) == b"\xff":
                    code = f.read(1)
                    if code and code[0] in (0xC0, 0xC1, 0xC2, 0xC3):
                        f.read(3)
                        h, w = struct.unpack(">HH", f.read(4))
                        return w, h
                    length = struct.unpack(">H", f.read(2))[0]
                    f.seek(length - 2, 1)
        except (OSError, struct.error):
            return None
        return None
    if head[:4] == b"RIFF" and head[8:16] == b"WEBP":
        if head[12:16] == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h
        if head[12:16] == b"VP8 " and len(head) >= 30:
            w = struct.unpack("<H", head[26:28])[0] & 0x3FFF
            h = struct.unpack("<H", head[28:30])[0] & 0x3FFF
            return w, h
    return None
