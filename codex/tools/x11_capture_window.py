import ctypes
import ctypes.util
import os
import sys

from PIL import Image


class XWindowAttributes(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_int),
        ("y", ctypes.c_int),
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("border_width", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("visual", ctypes.c_void_p),
        ("root", ctypes.c_ulong),
        ("klass", ctypes.c_int),
        ("bit_gravity", ctypes.c_int),
        ("win_gravity", ctypes.c_int),
        ("backing_store", ctypes.c_int),
        ("backing_planes", ctypes.c_ulong),
        ("backing_pixel", ctypes.c_ulong),
        ("save_under", ctypes.c_int),
        ("colormap", ctypes.c_ulong),
        ("map_installed", ctypes.c_int),
        ("map_state", ctypes.c_int),
        ("all_event_masks", ctypes.c_long),
        ("your_event_mask", ctypes.c_long),
        ("do_not_propagate_mask", ctypes.c_long),
        ("override_redirect", ctypes.c_int),
        ("screen", ctypes.c_void_p),
    ]


class XImage(ctypes.Structure):
    _fields_ = [
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("xoffset", ctypes.c_int),
        ("format", ctypes.c_int),
        ("data", ctypes.c_void_p),
        ("byte_order", ctypes.c_int),
        ("bitmap_unit", ctypes.c_int),
        ("bitmap_bit_order", ctypes.c_int),
        ("bitmap_pad", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("bytes_per_line", ctypes.c_int),
        ("bits_per_pixel", ctypes.c_int),
        ("red_mask", ctypes.c_ulong),
        ("green_mask", ctypes.c_ulong),
        ("blue_mask", ctypes.c_ulong),
    ]


def mask_to_shift_and_scale(mask):
    shift = 0
    while mask and not (mask & 1):
        mask >>= 1
        shift += 1
    max_value = mask or 1
    return shift, max_value


def channel(value, mask):
    shift, max_value = mask_to_shift_and_scale(mask)
    return int((((value & mask) >> shift) * 255) / max_value)


window_id = int(os.environ["WINID"], 0)
out_path = os.environ.get("OUT", "/tmp/x11_window_capture.png")

lib = ctypes.CDLL(ctypes.util.find_library("X11"))
lib.XOpenDisplay.restype = ctypes.c_void_p
lib.XGetImage.restype = ctypes.POINTER(XImage)
lib.XGetWindowAttributes.argtypes = [
    ctypes.c_void_p,
    ctypes.c_ulong,
    ctypes.POINTER(XWindowAttributes),
]
lib.XGetImage.argtypes = [
    ctypes.c_void_p,
    ctypes.c_ulong,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_uint,
    ctypes.c_uint,
    ctypes.c_ulong,
    ctypes.c_int,
]
lib.XCloseDisplay.argtypes = [ctypes.c_void_p]
lib.XCloseDisplay.restype = ctypes.c_int

display = lib.XOpenDisplay(None)
if not display:
    raise RuntimeError("Could not open X display")

attrs = XWindowAttributes()
if not lib.XGetWindowAttributes(display, window_id, ctypes.byref(attrs)):
    raise RuntimeError(f"Could not read attributes for window {window_id:#x}")

ZPIXMAP = 2
ALL_PLANES = ctypes.c_ulong(-1).value
ximg = lib.XGetImage(
    display,
    window_id,
    0,
    0,
    attrs.width,
    attrs.height,
    ALL_PLANES,
    ZPIXMAP,
)
if not ximg:
    raise RuntimeError(f"XGetImage failed for window {window_id:#x}")

img = ximg.contents
raw = ctypes.string_at(ctypes.c_void_p(img.data), img.bytes_per_line * img.height)
order = "little" if img.byte_order == 0 else "big"
bytes_per_pixel = max(1, img.bits_per_pixel // 8)

rgb = bytearray(img.width * img.height * 3)
for y in range(img.height):
    row = y * img.bytes_per_line
    out_row = y * img.width * 3
    for x in range(img.width):
        offset = row + x * bytes_per_pixel
        value = int.from_bytes(raw[offset : offset + bytes_per_pixel], order)
        p = out_row + x * 3
        rgb[p] = channel(value, img.red_mask)
        rgb[p + 1] = channel(value, img.green_mask)
        rgb[p + 2] = channel(value, img.blue_mask)

Image.frombytes("RGB", (img.width, img.height), bytes(rgb)).save(out_path)
lib.XCloseDisplay(display)

print(
    f"saved={out_path} window={window_id:#x} "
    f"size={img.width}x{img.height} depth={img.depth} bpp={img.bits_per_pixel}"
)
