"""
ascii_cam.py - live webcam -> coloured ASCII art (like the TikTok)

Install:   pip install opencv-python numpy
Run:       python ascii_cam.py            (webcam)
           python ascii_cam.py video.mp4  (any video file)

Keys:  q = quit | b = ASCII/blocks style | c = colour on/off | + / - = more/less detail | s = save screenshot
"""
import sys
import time

import cv2
import numpy as np

# Characters from "dark" to "bright". More ink = brighter pixel.
CHARS = " .'`^,:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
CELL_W, CELL_H = 8, 12  # size of one character "tile" in pixels


def build_glyphs():
    """Draw every character ONCE into a small tile. Returns array (n_chars, CELL_H, CELL_W)."""
    glyphs = []
    for ch in CHARS:
        tile = np.zeros((CELL_H, CELL_W), np.uint8)
        cv2.putText(tile, ch, (0, CELL_H - 3), cv2.FONT_HERSHEY_PLAIN,
                    0.8, 255, 1, cv2.LINE_AA)
        glyphs.append(tile)
    return np.stack(glyphs).astype(np.float32) / 255.0


def build_block_glyphs():
    """Fake the blocks ' ░▒▓█' (OpenCV's font can't draw them) using dot patterns.
    Each tile has more 'on' pixels than the last: 0%, 25%, 50%, 75%, 100%."""
    yy, xx = np.mgrid[0:CELL_H, 0:CELL_W]
    patterns = [
        np.zeros((CELL_H, CELL_W), bool),          # ' '
        (yy % 2 == 0) & (xx % 2 == 0),             # ░ light
        (yy + xx) % 2 == 0,                        # ▒ medium (checkerboard)
        ~((yy % 2 == 0) & (xx % 2 == 0)),          # ▓ dark
        np.ones((CELL_H, CELL_W), bool),           # █ full
    ]
    return np.stack(patterns).astype(np.float32)


def frame_to_ascii(frame, glyphs, cols, use_colour=True):
    h, w = frame.shape[:2]
    # Characters are taller than wide, so we need fewer rows to keep the shape right
    rows = max(1, int(cols * (h / w) * (CELL_W / CELL_H)))

    # 1) Shrink the frame: 1 pixel = 1 character
    small = cv2.resize(frame, (cols, rows), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    # 2) Brightness (0-255) -> index into the glyph list
    idx = (gray.astype(np.int32) * (len(glyphs) - 1)) // 255

    # 3) Look up the glyph tile for every cell at once (numpy fancy indexing, no loops!)
    tiles = glyphs[idx]                                   # (rows, cols, CELL_H, CELL_W)
    mask = tiles.transpose(0, 2, 1, 3).reshape(rows * CELL_H, cols * CELL_W)

    # 4) Paint each character with the colour of its original pixel
    if use_colour:
        colour = np.repeat(np.repeat(small, CELL_H, axis=0), CELL_W, axis=1).astype(np.float32)
        colour = np.clip(colour * 1.4, 0, 255)            # little boost so it pops
    else:
        colour = np.full((rows * CELL_H, cols * CELL_W, 3), (80, 255, 80), np.float32)  # matrix green
    return (colour * mask[..., None]).astype(np.uint8)


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else 0
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("Could not open camera/video 😭 - is another app using the webcam?")
        return

    styles = [build_glyphs(), build_block_glyphs()]   # 0 = ASCII, 1 = blocks
    style = 0
    cols, use_colour = 120, True
    prev = time.time()

    while True:
        ok, frame = cap.read()
        if not ok:
            if source != 0:                               # loop video files
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            break
        if source == 0:
            frame = cv2.flip(frame, 1)                    # mirror the webcam

        out = frame_to_ascii(frame, styles[style], cols, use_colour)

        now = time.time()
        fps = 1 / max(now - prev, 1e-6)
        prev = now
        cv2.putText(out, f"{fps:.0f} fps | {cols} cols", (10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow("ASCII cam (q to quit)", out)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("b"):
            style = 1 - style                             # flip 0 <-> 1
        elif key == ord("c"):
            use_colour = not use_colour
        elif key in (ord("+"), ord("=")):
            cols = min(cols + 10, 240)
        elif key == ord("-"):
            cols = max(cols - 10, 40)
        elif key == ord("s"):
            name = f"ascii_{int(now)}.png"
            cv2.imwrite(name, out)
            print("saved", name)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()