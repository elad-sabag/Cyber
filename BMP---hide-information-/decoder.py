from PIL import Image
import stepic
import struct

MARK_APPEND = b"APND"
MARK_STEG = "STEG:"


def pixel_data_end(bmp):
    if bmp[0:2] != b"BM":
        raise ValueError("Not a BMP file")
    start = struct.unpack_from("<I", bmp, 10)[0]
    width, height = struct.unpack_from("<ii", bmp, 18)
    bpp = struct.unpack_from("<H", bmp, 28)[0]
    row_size = ((width * bpp + 31) // 32) * 4
    return start + row_size * abs(height)


def read_append(path):
    with open(path, "rb") as f:
        bmp = f.read()
    tail = bmp[pixel_data_end(bmp):]
    if tail[:4] != MARK_APPEND:
        return None
    length = struct.unpack_from("<I", tail, 4)[0]
    data = tail[8:8 + length]
    if len(data) != length:
        return None
    return data.decode("utf-8")


def read_steg(path):
    text = stepic.decode(Image.open(path))
    if not text.startswith(MARK_STEG):
        return None
    return text[len(MARK_STEG):]


def decode(path):
    msg = read_append(path)
    if msg is not None:
        return 1, msg
    msg = read_steg(path)
    if msg is not None:
        return 2, msg
    return None, None


if __name__ == "__main__":
    path = input("File name to decode: ")

    msg = read_append(path)
    if msg is not None:
        method = 1

    msg = read_steg(path)
    if msg is not None:
        method = 2
    else:
        method = None

    if method is None:
        print("No hidden data found")
    else:
        print(f"Method detected:{method}")
        print("Message:", msg)