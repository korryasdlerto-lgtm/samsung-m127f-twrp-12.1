#!/usr/bin/env python3
"""Put the files that are not in this repository into the device tree.

usage: tools/get-prebuilts.py RECOVERY_IMG VENDOR_IMG

RECOVERY_IMG  a released TWRP image of this project: kernel, dtb and dtbo
VENDOR_IMG    raw ext4 vendor.img of stock M127FXXS9DXJ1: TEEGRIS, keymaster, gatekeeper
              (AP_*.tar.md5 -> super.img.lz4 -> lz4 -> simg2img -> lpunpack)

Needs debugfs (e2fsprogs), no root. Every file is checked against prebuilts.sha256.
"""
import hashlib
import os
import struct
import subprocess
import sys
import tempfile

TREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = "recovery/root/vendor/"


def boot_parts(path):
    data = open(path, "rb").read()
    if data[:8] != b"ANDROID!":
        sys.exit(f"{path}: not an Android boot image")
    f = struct.unpack("<9I", data[8:44])
    kernel, ramdisk, second, page, version = f[0], f[2], f[4], f[7], f[8]
    if version != 2:
        sys.exit(f"{path}: header version {version}, expected 2")
    dtbo, dtbo_at = struct.unpack("<IQ", data[1632:1644])
    dtb = struct.unpack("<I", data[1648:1652])[0]
    pad = lambda n: (n + page - 1) // page * page
    dtb_at = page + pad(kernel) + pad(ramdisk) + pad(second) + pad(dtbo)
    return {
        "prebuilt/Image": data[page:page + kernel],
        "prebuilt/dtbo.img": data[dtbo_at:dtbo_at + dtbo],
        "prebuilt/dtb.img": data[dtb_at:dtb_at + dtb],
    }


def vendor_file(image, path):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "file")
        subprocess.run(["debugfs", "-R", f"dump /{path} {out}", image], capture_output=True)
        return open(out, "rb").read() if os.path.exists(out) else b""


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    recovery, vendor = sys.argv[1:]
    boot = boot_parts(recovery)
    files, bad = {}, []
    for line in open(os.path.join(TREE, "prebuilts.sha256")):
        want, path = line.split(None, 1)
        path = path.strip()
        data = boot[path] if path in boot else vendor_file(vendor, path[len(VENDOR):])
        if hashlib.sha256(data).hexdigest() == want:
            files[path] = data
        else:
            bad.append(path)
    if bad:
        sys.exit("missing or different, nothing written:\n  " + "\n  ".join(bad))
    for path, data in files.items():
        out = os.path.join(TREE, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(data)
        if path.startswith(VENDOR + "bin/"):
            os.chmod(out, 0o755)
    print(f"{len(files)} files written, all checksums match")


if __name__ == "__main__":
    main()
