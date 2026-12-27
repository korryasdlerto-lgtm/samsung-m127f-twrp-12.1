# TWRP for Samsung Galaxy M12 (SM-M127F)

[На русском](README.ru.md)

Unofficial TWRP 3.7.1 (branch `twrp-12.1`) for the Galaxy M12, codename `m12`, Exynos 850. It opens the encrypted `/data` partition with your PIN.

Current version: **UNOFFICIAL-v3** (2026-12-25), tested on one SM-M127F. Download: [Releases](https://github.com/korryasdlerto-lgtm/samsung-m127f-twrp-12.1/releases). Discussion: [XDA thread](https://xdaforums.com/t/recovery-unofficial-twrp-3-7-1-for-galaxy-m12-sm-m127f-with-decryption.4815128/).

## Status

| Works on the phone | |
|---|---|
| Boot, display, touch | yes |
| Decryption of `/data` with a PIN | yes, tested with Android 16 (One UI 8) |
| ZIP installation, including ROMs that resize dynamic partitions | yes |
| Format Data (f2fs) | yes |
| microSD card, ADB, copying files from the phone over USB (MTP) | yes |
| Mounting `/data` (read and write), `system`, `vendor`, `product`, `odm` (read-only) | yes |
| Fastboot (fastbootd), including flashing | yes |
| Backup and restore | yes |

**Not tested:** decryption with a password or a pattern, copying files to the phone over MTP, USB OTG, installation with Odin, other models (SM-M127G, SM-M127N).

**Known issue:** the on-screen keyboard follows one finger. If the second finger touches before the first one is lifted, a letter can be lost.

## Installation

You need an unlocked bootloader. In a TWRP that is already installed: Install → Install Image → select the `.img` → **Recovery** only → swipe → Reboot → Recovery.

The interface starts in English since v4. To change it: Settings → the globe tab. In v3 it starts in Russian: Настройки → the globe tab → English.

If your PIN is not accepted, do not press Format Data: it erases all your files.

## Changes compared with plain TWRP

- `0001` lowers the memory use of the build
- `0002` creates the keyring that is needed to open files in `/data`
- `0003` keeps the status bar clear of the camera notch
- `0004` fixes MTP programs on Linux that crash when they open the phone
- `0005` lets Format Data work when the data could not be decrypted
- `0006` releases the `vendor` partition before a ZIP is installed (`Device or resource busy`)
- `0007` fixes lost taps on the on-screen keyboard
- `0008` stops MTP from creating thousands of threads while a large file is copied to the phone with `adb push` (since v4)

How decryption works: `init.recovery.crypto.rc` starts TEEGRIS, keymaster 4.0 and gatekeeper of the stock firmware. EFS is mounted read-only. `tee_ram_copy.sh` gives the TEE a copy of its folder in RAM, because it needs to write its counter of PIN attempts.

## Building

Files that belong to Samsung and the prebuilt kernel are not in this repository. `tools/get-prebuilts.py` takes the kernel, `dtb` and `dtbo` from a released image of this project, and the TEE files from the `vendor.img` of stock `M127FXXS9DXJ1`. It checks each file against `prebuilts.sha256`.

```bash
repo init --depth=1 -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-12.1
repo sync -c -j4 --no-tags
git clone https://github.com/korryasdlerto-lgtm/samsung-m127f-twrp-12.1.git device/samsung/m12
D=$PWD/device/samsung/m12
$D/tools/get-prebuilts.py TWRP-12.1-M12-SM-M127F-UNOFFICIAL-v3.img vendor.img

git -C build/soong apply $D/patches/0001-*.patch      # optional, for a PC with 16 GB RAM
git -C system/vold apply $D/patches/0002-*.patch
for p in $D/patches/000[3-8]-*.patch; do git -C bootable/recovery apply $p; done

$D/tools/build.sh $PWD
```

Result: `out/target/product/m12/recovery.img`, at most 55,574,528 bytes.

If you changed only the theme or TWRP libraries, delete `out/target/product/m12/obj/FAKE/relink_libraries_intermediates/relink_libraries-timestamp` before you build again, or old files can stay in the image.

`tools/check_libs.py out/target/product/m12/recovery/root` checks that the Samsung services find all their libraries. Ignore `str*` and `memchr` in its report.

## Credits

- [TeamWin](https://github.com/TeamWin) and [minimal-manifest-twrp](https://github.com/minimal-manifest-twrp)
- [theshoqanebi](https://github.com/theshoqanebi): the prebuilt 4.19.172 kernel, from the TWRP 3.7.1 build of 2024-09-08; see the [M12 kernel patches](https://github.com/theshoqanebi/android_samsung_m12_upstream_patches)
- [AKNoryx28](https://github.com/AKNoryx28/android_device_samsung_M12-twrp): earlier M12 device tree, used as a reference
