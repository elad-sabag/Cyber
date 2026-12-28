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


def hide_append(in_path, out_path, msg):
    with open(in_path, "rb") as f:
        bmp = f.read()
    end = pixel_data_end(bmp)
    data = msg.encode("utf-8")
    extra = MARK_APPEND + struct.pack("<I", len(data)) + data
    with open(out_path, "wb") as f:
        f.write(bmp[:end] + extra)


def hide_steg(in_path, out_path, msg):
    with open(in_path, "rb") as f:
        bmp = bytearray(f.read())
    if pixel_data_end(bmp) > len(bmp):
        raise ValueError("Corrupt BMP file")
    start = struct.unpack_from("<I", bmp, 10)[0]
    width, height = struct.unpack_from("<ii", bmp, 18)
    bpp = struct.unpack_from("<H", bmp, 28)[0]
    if bpp not in (24, 32):
        raise ValueError("Only 24-bit or 32-bit BMP files are supported")
    bytes_per_pixel = bpp // 8
    row_size = ((width * bpp + 31) // 32) * 4

    im = Image.open(in_path)
    im1 = stepic.encode(im, (MARK_STEG + msg).encode("utf-8"))

    before = list(im.getdata())
    after = list(im1.getdata())
    for i in range(len(after)):
        if after[i] != before[i]:
            x = i % width
            y = i // width
            row = y if height < 0 else abs(height) - 1 - y
            pos = start + row * row_size + x * bytes_per_pixel
            pixel = after[i]
            bmp[pos] = pixel[2]
            bmp[pos + 1] = pixel[1]
            bmp[pos + 2] = pixel[0]

    with open(out_path, "wb") as f:
        f.write(bmp)


if __name__ == "__main__":
    method = input("Method? 1 = append to file, 2 = steganography: ")
    in_path = input("Source image name: ")
    out_path = input("Output file name: ")
    msg = input("Enter the message to hide: ")
    if method == "1":
        hide_append(in_path, out_path, msg)
    else:
        hide_steg(in_path, out_path, msg)
    print("Done, saved to " + out_path)