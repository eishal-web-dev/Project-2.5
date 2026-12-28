"""Experiment 28: Reed-Solomon erasure recovery."""
from reedsolo import RSCodec
import zlib
import numpy as np

FRAME_BYTES = 162
DATA_BYTES = 37
PARITY_BYTES = FRAME_BYTES - DATA_BYTES

rs = RSCodec(PARITY_BYTES)

def encode(text):
    data = text.encode("ascii")
    if len(data) > 32:
        raise ValueError("Maximum message length: 32 bytes")

    payload = bytes([len(data)]) + data.ljust(32, b"\0")
    checksum = zlib.crc32(payload).to_bytes(4, "big")
    codeword = bytes(rs.encode(payload + checksum))

    assert len(codeword) == FRAME_BYTES
    return np.frombuffer(codeword, dtype=np.uint8).copy()

def decode(symbols, erased):
    try:
        raw = bytes(rs.decode(
            bytearray(symbols),
            erase_pos=list(map(int, erased))
        )[0])

        payload, checksum = raw[:-4], raw[-4:]

        if zlib.crc32(payload).to_bytes(4, "big") != checksum:
            return ""

        length = payload[0]
        if not 1 <= length <= 32:
            return ""

        return payload[1:1+length].decode("ascii")

    except Exception:
        return ""

if __name__ == "__main__":
    rng = np.random.default_rng(28001)
    text = "HI, I'M EISHAL FROM PAKISTAN"

    for loss in (0, 25, 50, 60, 75, 80, 85, 100):
        success = 0

        for _ in range(100):
            symbols = encode(text)
            count = round(len(symbols) * loss / 100)
            start = int(rng.integers(0, len(symbols)-count+1))
            erased = np.arange(start, start+count)
            symbols[erased] = 0

            success += decode(symbols, erased) == text

        print(f"Loss {loss:3}% | Recovered {success}/100")


def decode_soft(metrics, threshold):
    metrics = np.asarray(metrics).reshape(FRAME_BYTES, 8)
    symbols = np.packbits(
        (metrics > 0).astype(np.uint8), axis=1
    ).ravel()

    reliability = np.min(np.abs(metrics), axis=1)
    erased = np.flatnonzero(reliability < threshold)

    return decode(symbols, erased)


if __name__ == "__main__":
    rng = np.random.default_rng(28002)
    print("\nAutomatic erasure detection:")

    for loss in (0, 25, 50, 60, 75, 80, 100):
        success = 0
        for _ in range(100):
            bits = np.unpackbits(encode(text))
            soft = (2.0 * bits - 1) * 5
            soft += rng.normal(0, .3, len(bits))

            count = round(len(bits) * loss / 100)
            start = int(rng.integers(0, len(bits)-count+1))
            soft[start:start+count] = rng.normal(0, .3, count)

            success += decode_soft(soft, 1.2) == text

        print(f"Loss {loss:3}% | Recovered {success}/100")
