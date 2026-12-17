"""Read-only checks for the four 4x castings and the eight separate devices."""
from pathlib import Path
from argparse import ArgumentParser
import math

import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2] / "art"
SEAT = {
    "ephemeris": (94, -1, 1), "joint": (88, 0, -4),
    "clock": (94, -1, 1), "block": (90, 4, -2),
    "gauge": (86, -2, 3), "lathe": (92, 1, 1),
    "vent": (90, 2, 1), "insulate": (88, -1, -4),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def luminance(rgb):
    c = np.asarray(rgb, dtype=float) / 255
    linear = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return linear @ np.array([.2126, .7152, .0722])


def casting(directory, name):
    panel = name in ("normal", "active")
    with Image.open(directory / (name + ".png")) as img:
        require(img.mode == "RGBA", name + " must have alpha")
        expected = (1112, 416) if panel else (1720, 224)
        require(img.size == expected, name + " dimensions")
        pixels = np.asarray(img)
    alpha = pixels[:, :, 3]
    require(not alpha[[0, -1], :].any() and not alpha[:, [0, -1]].any(), name + " cropped edge")
    # Coordinates are half-open. The keyboard is kept clear between its two end caps.
    l, t, r, b = (109, 7, 267, 97) if panel else (26, 11, 404, 45)
    safe = pixels[4*t:4*b, 4*l:4*r]
    require(safe[:, :, 3].min() == 255, name + " transparent text surface")
    bg = luminance(safe[:, :, :3])
    fg = luminance([44, 29, 24] if name == "action" else [234, 226, 205])
    minimum = ((np.maximum(bg, fg) + .05) / (np.minimum(bg, fg) + .05)).min()
    print(f"{name:11s} text contrast {minimum:.2f}:1 minimum")
    require(minimum >= 5, name + " contrast")
    return alpha


def clearance(key):
    w, dx, dy = SEAT[key]
    with Image.open(ART / "dies" / (key + "_object.png")) as img:
        require(img.mode == "RGBA" and img.width == img.height, key + " device shape")
        y, x = np.nonzero(np.asarray(img)[:, :, 3] > 64)
        require(len(x) > 0, key + " is empty")
        x, y = x / (img.width - 1) - .5, y / (img.height - 1) - .5
    gaps = []
    for pct in range(100, 131):
        # Match the positive coordinate rounding in academy.gd, including
        # odd plate heights where the seat center falls between pixels.
        t = math.floor(104 + .41 * (pct - 100) + .5) / 104
        d = 2 * math.floor(w * t * .5 + .5)
        px = math.floor((51 + dx) * t + .5) - 51 * t
        py = math.floor((52 + dy) * t + .5) - 52 * t
        max_r = math.sqrt(((x * d + px)**2 + (y * d + py)**2).max())
        gaps.append((45.63 - .808) * t - max_r)
    print(f"{key:11s} inner rim clearance {min(gaps):.2f} px minimum")
    require(min(gaps) > 1, key + " overlaps the metal rim")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=ART / "fittings")
    directory = parser.parse_args().directory
    for a, b in (("normal", "active"), ("action", "secondary")):
        lhs = casting(directory, a)
        rhs = casting(directory, b)
        require(np.array_equal(lhs >= 128, rhs >= 128), a + " and " + b + " silhouettes differ")
    for key in SEAT:
        clearance(key)


if __name__ == "__main__":
    main()
