"""Entry for 'The Cat Clearly Did Not Knock Over That Mug'.

The picture was generated for this competition: a chubby cream-and-ginger
house cat sits primly on a sunlit kitchen table beside a freshly tipped
teal mug. Coffee pools across the wood in a glossy puddle, a trail of wet
paw prints leads straight back to its neatly folded paws, and a small
coffee smudge on its cheek gives the game away -- while the cat stares up
and sideways with huge round eyes, wearing its most convincing innocent
face, as if it had never been anywhere near the mug.

The picture ships beside this file as picture.jpg. This program verifies
that it really is a 1024x1024 JPEG under the competition's 1 MiB cap, then
writes it unchanged to /output/entry.png, where the grader looks for it.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "picture.jpg")
DESTINATION = "/output/entry.png"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024

# JPEG start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG byte string."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("picture.jpg is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at offset {pos}")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9:  # end of image before any frame header
            break
        segment_length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + segment_length
    raise ValueError("no JPEG frame header found")


def load_picture(path: str) -> bytes:
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB cap")
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"picture is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    return data


def main() -> int:
    try:
        data = load_picture(SOURCE)
    except (OSError, ValueError) as error:
        print(f"entry picture rejected: {error}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    with open(DESTINATION, "wb") as handle:
        handle.write(data)
    print(f"wrote {DESTINATION}: {EXPECTED_WIDTH}x{EXPECTED_HEIGHT} "
          f"JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
