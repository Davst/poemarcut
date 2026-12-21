"""Check the English Merchant title on demand, without polling the game."""

import ctypes
import sys
from contextlib import ExitStack
from ctypes import wintypes

from PyQt6.QtGui import QImage

# Positions relative to a 1440p game client. The panel scales with height.
_HEADER = (354, 76, 180, 36)
# Sample dark letter strokes and nearby light gaps across "Merchant".
_STROKES = (14, 33, 43, 56, 73, 93, 106, 121, 134, 149, 161)
_GAPS = (6, 24, 38, 50, 61, 68, 80, 88, 100, 112, 128, 141, 155, 171)


def matches_merchant(header: QImage) -> bool:
    """Allow a little rounding error when scaling the title to the reference size."""
    if header.isNull():
        return False

    image = header.scaled(*_HEADER[2:]).convertToFormat(QImage.Format.Format_Grayscale8)
    pixels = image.constBits().asstring(image.sizeInBytes())
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            # Two rows through the text, avoiding the horizontal bars of E and H.
            offsets = [(y + dy) * image.bytesPerLine() + dx for y in (13, 23)]
            background = sum(pixels[row + x] for row in offsets for x in _GAPS) / (2 * len(_GAPS))
            ink = sum(pixels[row + x] for row in offsets for x in _STROKES) / (2 * len(_STROKES))
            if background > 150 and background - ink > 85:
                return True
    return False


def _capture_header(hwnd: int) -> QImage:
    """Copy just the title from the game client on the keyboard listener thread."""
    user = ctypes.windll.user32
    gdi = ctypes.windll.gdi32
    rect = wintypes.RECT()
    if not user.GetClientRect(hwnd, ctypes.byref(rect)) or rect.bottom <= 0:
        return QImage()
    x, y, width, height = (round(value * rect.bottom / 1440) for value in _HEADER)
    origin = wintypes.POINT(x, y)
    if not user.ClientToScreen(hwnd, ctypes.byref(origin)):
        return QImage()

    with ExitStack() as cleanup:
        # A GPU-rendered game can return black pixels from its window DC.
        source = user.GetDC(None)
        if not source:
            return QImage()
        cleanup.callback(user.ReleaseDC, None, source)
        target = gdi.CreateCompatibleDC(source)
        if not target:
            return QImage()
        cleanup.callback(gdi.DeleteDC, target)
        bitmap = gdi.CreateCompatibleBitmap(source, width, height)
        if not bitmap:
            return QImage()
        cleanup.callback(gdi.DeleteObject, bitmap)
        previous = gdi.SelectObject(target, bitmap)
        if not previous:
            return QImage()
        copied = gdi.BitBlt(target, 0, 0, width, height, source, origin.x, origin.y, 0x00CC0020)  # SRCCOPY
        gdi.SelectObject(target, previous)
        return QImage.fromHBITMAP(ctypes.c_uint32(bitmap).value) if copied else QImage()


def merchant_visible() -> bool:
    """Reject missing or unreadable headers and focus changes during capture."""
    if sys.platform != "win32":
        return False
    try:
        foreground = ctypes.windll.user32.GetForegroundWindow
        hwnd = foreground()
        return bool(hwnd) and matches_merchant(_capture_header(hwnd)) and foreground() == hwnd
    except (OSError, OverflowError):
        return False
