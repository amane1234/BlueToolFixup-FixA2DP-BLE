"""Check the advsets or a2dpcheck signatures of BlueToolFixup against an x86_64 bluetoothd slice."""
import argparse
from pathlib import Path
import re
import struct
import uuid


def take(fmt, data, offset, end):
    if offset < 0 or offset + struct.calcsize(fmt) > end:
        raise ValueError("truncated Mach-O structure")
    return struct.unpack_from(fmt, data, offset)


def inspect(data):
    magic, cpu, _, kind, count, size, _, _ = take("<8I", data, 0, len(data))
    if (magic, cpu, kind) != (0xfeedfacf, 0x01000007, 2):
        raise ValueError("expected a thin x86_64 executable (extract the slice with lipo)")
    end = 32 + size
    if end > len(data):
        raise ValueError("truncated load commands")
    pos = 32
    identity = None
    code = None
    for _ in range(count):
        cmd, length = take("<II", data, pos, end)
        limit = pos + length
        if length < 8 or length % 8 or limit > end:
            raise ValueError("invalid load command size")
        if cmd == 0x1b:
            if length != 24 or identity:
                raise ValueError("invalid LC_UUID")
            identity = uuid.UUID(bytes=data[pos+8:limit])
        if cmd == 0x19:
            sections, = take("<I", data, pos + 64, limit)
            if length != 72 + sections * 80:
                raise ValueError("invalid segment size")
            for i in range(sections):
                section = pos + 72 + i * 80
                name, segment, _, nbytes, offset = take("<16s16sQQI", data, section, limit)
                if (name.rstrip(b"\0"), segment.rstrip(b"\0")) == (b"__text", b"__TEXT"):
                    if code or offset + nbytes > len(data):
                        raise ValueError("invalid text section")
                    code = (offset, nbytes)
        pos = limit
    if pos != end or not identity or not code:
        raise ValueError("missing or invalid UUID/text section")
    return identity, code


PATCH_SETS = {
    # name in the output: (C array of the original bytes, C array of its mask or None)
    "advsets": [(name, f"k{name}Original26", None) for name in
                ("SpecAdvSetsCap", "ExtScanCap", "LeEventMask", "AdvSetAddr", "ExtCreateConn", "AdvSetAddrResend")],
    "a2dp": [("FastConnectA2DPGate", "kFastConnectA2DPGateOriginal14_0", "kFastConnectA2DPGateMask14_0")],
    "a2dp-legacy": [("FastConnectA2DPGate12", "kFastConnectA2DPGateOriginal12_0", "kFastConnectA2DPGateMask12_0")],
}


def c_array(source, name):
    array = re.search(re.escape(name) + r"\[\]\s*=\s*\{([^}]*)\}", source, re.S)
    if not array:
        raise ValueError(f"missing array: {name}")
    body = re.sub(r"//[^\n]*|/\*.*?\*/", "", array[1], flags=re.S)
    return bytes(int(part.strip(), 0) for part in body.split(",") if part.strip())


def matcher(pattern, mask):
    # Bytes with a zero mask match anything; partial masks are not used by these patterns
    if mask is None:
        return re.compile(re.escape(pattern))
    if len(mask) != len(pattern) or any(m not in (0, 0xff) for m in mask):
        raise ValueError("mask must be as long as the pattern and use 0x00/0xff only")
    return re.compile(b"".join(b"." if m == 0 else re.escape(bytes([p])) for p, m in zip(pattern, mask)), re.S)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--expected-uuid", type=uuid.UUID, required=True)
    parser.add_argument("--patches", choices=sorted(PATCH_SETS), default="advsets",
                        help="patch set to check (default: advsets)")
    args = parser.parse_args()
    data = args.binary.read_bytes()
    identity, (start, size) = inspect(data)
    if identity != args.expected_uuid:
        raise ValueError(f"UUID mismatch: {identity}")
    source = (Path(__file__).resolve().parents[1] / "BrcmPatchRAM/BlueToolFixup.cpp").read_text()
    for name, original, mask in PATCH_SETS[args.patches]:
        pattern = c_array(source, original)
        if not pattern:
            raise ValueError(f"{name}: empty pattern")
        regex = matcher(pattern, c_array(source, mask) if mask else None)
        hits = [m.start() for m in regex.finditer(data, start, start + size)]
        if len(hits) != 1:
            raise ValueError(f"{name}: {len(hits)} matches" + (f" at {', '.join(hex(h) for h in hits)}" if hits else ""))
        offset = hits[0]
        if offset // 4096 != (offset + len(pattern) - 1) // 4096:
            raise ValueError(f"{name}: spans two validation pages")
        print(f"{name}: 0x{offset:x}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
