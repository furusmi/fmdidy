from packgod import repack, unpack
from util import clean


def main():
    print("Unpacking...")
    decompressed_files = unpack()
    print("Repacking...")
    repack(decompressed_files)
    print("Removing unpacked files...")
    clean()
    print("no didy 💀")


main()
