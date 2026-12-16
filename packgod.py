import os
import struct
import zstandard
import hashlib
import util
from draw import censor, replace

HEADER_SIZE = 0x20
IV_OFFSET = 0x08
TABLE_SIZE_OFFSET = 0x1C
SEGMENT_SIZE = 0x10000
SEGMENT_RECORD_FORMAT = "<QIII"
SEGMENT_RECORD_SIZE = struct.calcsize(SEGMENT_RECORD_FORMAT)


def unpack():
    decompressed_files = []
    output_dir = "cgs_unpacked"
    os.rename("cg.npk", "cg_old.npk")
    with open("cg_old.npk", "rb") as cgs:
        if (header := cgs.read(HEADER_SIZE))[:4] != b"NPK3": # i really am this fucking saucy with python
            raise ValueError("weird ass file exception")
        
        iv = header[IV_OFFSET: IV_OFFSET + 16]
        (table_size,) = struct.unpack_from("<I", header, TABLE_SIZE_OFFSET)
        files = util.decrypt(cgs.read(table_size), iv)
        didy_paths = util.get_didy()

        ptr = 0
        while ptr + 1 < len(files):
            ptr += 1
            
            (path_len,) = struct.unpack_from("<H", files, ptr)
            ptr += 2
            file_path = files[ptr: ptr + path_len].decode("utf-8")
            ptr += path_len + 36

            (segment_cnt,) = struct.unpack_from("<I", files, ptr)
            ptr += 4

            outpath = os.path.join(output_dir, file_path.replace("\\", "/"))
            os.makedirs(os.path.dirname(outpath), exist_ok = True)

            with open(outpath, "wb") as output:
                for _ in range(segment_cnt):
                    (offset, esize, dsize, size) = struct.unpack_from(SEGMENT_RECORD_FORMAT, files, ptr)
                    ptr += SEGMENT_RECORD_SIZE

                    cgs.seek(offset)
                    segment = util.decrypt(cgs.read(esize), iv)

                    if dsize < size:
                        decompressor = zstandard.ZstdDecompressor().decompressobj()
                        segment = decompressor.decompress(segment)
                        decompressed_files.append(file_path)
                    
                    output.write(segment)
            if file_path in didy_paths:
                # the below line is extremely shitty for a number of reasons but it's also a one-time use script jackass im not exactly trying to inch out cycles here
                # PS: VSCode autocomplete stop trying to write my comments for me you middle-managing robo-fuck
                # this is why i'm switching back to vim
                censor(outpath) if file_path != "media/cg/sys/title/nitroplus-logo.png" else replace(outpath)
    return decompressed_files


def repack(decompressed_files):
    output_path = "cg.npk"
    dir = "cgs_unpacked"

    paths = util.list_files(dir)
    bytepaths = [p.encode("utf-8") for p in paths]
    sizes = [os.path.getsize(os.path.join(dir, p)) for p in paths]

    table_len = 0
    for path, size in zip(bytepaths, sizes):
        segment_count = 1 + size // SEGMENT_SIZE
        table_len += (len(path) + 43) + (20 * segment_count)
    etable_len = (table_len // 16 + 1) * 16

    with open(output_path, "wb") as output:
        output.write(b"NPK3")
        output.write(struct.pack("<I", 0x00000001))
        output.write(util.REPACK_IV)
        output.write(struct.pack("<II", len(paths), etable_len))
        output.write(b"\x00" * etable_len)

        file_table = b""
        for path, bytepath, size in zip(paths, bytepaths, sizes):
            sha256 = hashlib.sha256()
            segment_info = b""
            segment_cnt = 1 + size // SEGMENT_SIZE

            with open(os.path.join(dir, path), "rb") as source:
                for _ in range(segment_cnt):
                    chunk = source.read(SEGMENT_SIZE)
                    sha256.update(chunk)

                    schunk = chunk
                    if path in decompressed_files:
                        tschunk = util.compress(chunk)
                        if len(tschunk) < len(chunk):
                            schunk = tschunk

                    echunk = util.encrypt(schunk)

                    segment_info += struct.pack(
                        "<QIII",
                        output.tell(),
                        len(echunk),
                        len(schunk),
                        len(chunk),
                    )    

                    output.write(echunk)

            file_table += struct.pack("<BH", 0, len(bytepath)) + bytepath
            file_table += struct.pack("<I", size) + sha256.digest()
            file_table += struct.pack("<I", segment_cnt) + segment_info

        etable = util.encrypt(file_table)
        assert len(etable) == etable_len
        output.seek(HEADER_SIZE)
        output.write(etable)
