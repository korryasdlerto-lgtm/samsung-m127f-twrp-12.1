#!/system/bin/sh
# The TEE gatekeeper stores a failed-attempt counter in EFS before it checks a
# PIN and refuses to check anything if that write fails. EFS stays read-only in
# recovery, so give the TEE a copy in RAM. The copy is lost at reboot.
SRC=/mnt/vendor/efs/tee
RAM=/mnt/tee_ram

# names and contents; the exit code of toybox diff is 0 even for different files
sums() { (cd "$1" && find . -type f -exec sha256sum {} + | sort); }

[ -d "$SRC/srt" ] || { echo "tee_ram_copy: $SRC/srt not found" > /dev/kmsg; exit 1; }
mkdir -p "$RAM" &&
mount -t tmpfs -o mode=0700,uid=1000,gid=1000,size=16m tmpfs "$RAM" &&
cp -rp "$SRC/." "$RAM/" &&
[ -n "$(sums "$SRC")" ] && [ "$(sums "$SRC")" = "$(sums "$RAM")" ] &&
mount -o bind "$RAM" "$SRC" &&
echo "tee_ram_copy: ready" > /dev/kmsg && exit 0

# never leave the TEE with an incomplete copy
umount "$RAM" 2> /dev/null
echo "tee_ram_copy: failed, EFS stays read-only" > /dev/kmsg
exit 1
