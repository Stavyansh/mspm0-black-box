#!/bin/sh
# Download every datasheet used in this design from its publisher (or the distributor copy listed in README.md).
# The PDFs are copyrighted by their makers, so they are not stored in this repository.
cd "$(dirname "$0")" || exit 1
fail=0
get() {
    curl -sL --max-time 90 -A "Mozilla/5.0 (X11; Linux x86_64)" -o "$1.part" "$2"
    if [ "$(head -c 4 "$1.part" 2>/dev/null)" = "%PDF" ]; then
        mv "$1.part" "$1" && echo "ok      $1"
    else
        rm -f "$1.part" && echo "FAILED  $1  $2" && fail=1
    fi
}
get MSPM0G3507.pdf https://www.ti.com/lit/ds/symlink/mspm0g3507.pdf
get MAX-M10S_datasheet_UBX-20035208.pdf https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf
get MAX-M10S_integration_UBX-20053088.pdf https://content.u-blox.com/sites/default/files/MAX-M10S_IntegrationManual_UBX-20053088.pdf
get LSM6DS3TR-C.pdf https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf
get SPX3819.pdf https://www.maxlinear.com/ds/spx3819.pdf
get USBLC6-2.pdf https://www.st.com/resource/en/datasheet/usblc6-2.pdf
get CH340.pdf https://cdn.sparkfun.com/assets/5/0/a/8/5/CH340DS1.PDF
get DM3AT_microSD.pdf https://www.farnell.com/datasheets/2691071.pdf
get USB4105_USB-C.pdf https://gct.co/files/drawings/usb4105.pdf
get TC2030.pdf https://www.tag-connect.com/wp-content/uploads/bsk-pdf-manager/TC2030-CTX_1.pdf
get ABM8G_crystal.pdf https://abracon.com/Resonators/ABM8G.pdf
exit $fail
