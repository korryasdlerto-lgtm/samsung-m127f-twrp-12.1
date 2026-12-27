#!/bin/bash
# Build the recovery. usage: tools/build.sh /path/to/twrp-source (device tree in device/samsung/m12)
set -eo pipefail
cd "${1:?path to the TWRP source tree}"
export ALLOW_MISSING_DEPENDENCIES=true LC_ALL=C BUILD_USERNAME=user BUILD_HOSTNAME=localhost
source build/envsetup.sh
lunch twrp_m12-eng
build/soong/soong_ui.bash --make-mode -j4 recoveryimage
