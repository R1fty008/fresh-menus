"""Read and write the game's .big archive files."""
import os
import struct


def index(path):
    """Return {path inside the archive: (offset, size)}."""
    with open(path, "rb") as f:
        magic, _total = f.read(4), f.read(4)
        if magic != b"BIGF":
            raise ValueError("%s is not a .big file" % path)
        count, _header = struct.unpack(">II", f.read(8))
        files = {}
        for _ in range(count):
            offset, size = struct.unpack(">II", f.read(8))
            name = bytearray()
            while (c := f.read(1)) != b"\0":
                if not c:
                    raise ValueError("%s ends inside its file list" % path)
                name += c
            files[name.decode("latin-1")] = (offset, size)
    return files


def read(path, entry):
    with open(path, "rb") as f:
        f.seek(entry[0])
        return f.read(entry[1])


def write(path, files):
    """Write {inner path: bytes} as a .big file, sorted by name."""
    names = sorted(files, key=str.lower)
    header = 16 + sum(8 + len(n.encode("latin-1")) + 1 for n in names)
    offset, table, body = header, b"", []
    for n in names:
        data = files[n]
        table += struct.pack(">II", offset, len(data)) + n.encode("latin-1") + b"\0"
        body.append(data)
        offset += len(data)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"BIGF" + struct.pack("<I", offset) + struct.pack(">II", len(names), header))
        f.write(table)
        for data in body:
            f.write(data)
