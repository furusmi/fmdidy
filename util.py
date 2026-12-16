import os
import zstandard
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

REPACK_IV = b"GayLuigiGayLuigi" # this specific sequence of bytes is vital for repacking, if you change this value it won't work. trust me. 
AES_KEY = bytes.fromhex(open("aes", "r").read().strip())


def decrypt(data, iv):
    cipher = AES.new(AES_KEY, AES.MODE_CBC, iv)
    return unpad(cipher.decrypt(data), 16)


def encrypt(data):
    cipher = AES.new(AES_KEY, AES.MODE_CBC, REPACK_IV)
    return cipher.encrypt(pad(data, 16))


def compress(segment):
    compressor = zstandard.ZstdCompressor().compressobj()
    return compressor.compress(segment) + compressor.flush()


def list_files(dir):
    paths = []
    for subdir, _, files in os.walk(dir):
        for file_name in files:
            filepath = os.path.join(subdir, file_name)
            paths.append(os.path.relpath(filepath, dir).replace("\\", "/"))
    return sorted(paths)


def get_didy():
    paths = []
    with open("didyahhmedias", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            paths.append(line.replace("\\", "/"))
    return paths


def clean():
    for root, dirs, files in os.walk("cgs_unpacked", topdown=False):
        for file in files:
            os.remove(os.path.join(root, file))
        for dir in dirs:
            os.rmdir(os.path.join(root, dir))
    os.rmdir("cgs_unpacked")
