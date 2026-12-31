import sys


def nth_bit_present(my_byte, n):
    return (my_byte & (1 << n)) != 0


def data_to_bits(data):
    bits = []
    for i in range(len(data)):
        for j in range(7, -1, -1):
            bits.append(nth_bit_present(data[i], j))
    return bits


def set_final_bit(my_byte, ends_in_one):
    if ends_in_one:
        return my_byte if nth_bit_present(my_byte, 0) else my_byte + 1
    else:
        return my_byte - 1 if nth_bit_present(my_byte, 0) else my_byte


def bits_to_byte(bits):
    assert len(bits) == 8
    new_byte = 0
    for i in range(8):
        if bits[i]:
            new_byte |= 1 << (7 - i)
    return new_byte


def bits_to_bytes(bits):
    return bytes(bits_to_byte(bits[i:i + 8]) for i in range(0, len(bits), 8))


def read_bmp(path):
    with open(path, 'rb') as f:
        bmp = bytearray(f.read())
    if bmp[0:2] != b'BM':
        raise ValueError("Not a BMP file")
    # Pixel data offset is a 4-byte little-endian number at position 10
    start_offset = int.from_bytes(bmp[10:14], 'little')
    return bmp, start_offset


def hide(in_path, out_path, msg):
    bmp, start = read_bmp(in_path)

    payload = msg.encode('utf-8')
    # 32-bit length header + message
    bits = data_to_bits(len(payload).to_bytes(4, 'big')) + data_to_bits(payload)

    capacity = len(bmp) - start
    if len(bits) > capacity:
        raise ValueError(f"Message too big: need {len(bits)} bits, "
                         f"image holds {capacity} bits (~{capacity // 8 - 4} chars)")

    for i, bit in enumerate(bits):
        bmp[start + i] = set_final_bit(bmp[start + i], bit)

    with open(out_path, 'wb') as f:
        f.write(bmp)
    print(f"Hidden {len(payload)} bytes in {out_path}")


def reveal(path):
    bmp, start = read_bmp(path)
    bits = [nth_bit_present(bmp[i], 0) for i in range(start, len(bmp))]

    length = int.from_bytes(bits_to_bytes(bits[:32]), 'big')
    if length * 8 + 32 > len(bits):
        raise ValueError("No valid hidden message found")

    data = bits_to_bytes(bits[32:32 + length * 8])
    return data.decode('utf-8')


if __name__ == "__main__":
    # Usage:
    #   python bmp_hide.py hide   in.bmp out.bmp "secret message"
    #   python bmp_hide.py reveal out.bmp
    if len(sys.argv) >= 5 and sys.argv[1] == "hide":
        hide(sys.argv[2], sys.argv[3], sys.argv[4])
    elif len(sys.argv) >= 3 and sys.argv[1] == "reveal":
        print(reveal(sys.argv[2]))
    else:
        print(__doc__ or "Usage:\n  hide   in.bmp out.bmp \"message\"\n  reveal out.bmp")