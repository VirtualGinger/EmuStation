#!/usr/bin/env bash
set -Eeuo pipefail

USB_MOUNT="${EMUSTATION_USB_MOUNT:-/mnt/emustation-usb}"

say() { printf '[EmuStation USB] %s\n' "$*"; }

if ! command -v lsblk >/dev/null 2>&1; then
    say "ERROR: lsblk is required (install util-linux)."
    exit 1
fi

if ! command -v mountpoint >/dev/null 2>&1; then
    say "ERROR: mountpoint is required."
    exit 1
fi

if [[ ! -d "$USB_MOUNT" ]]; then
    sudo mkdir -p "$USB_MOUNT"
fi

# If the expected mount is already mounted, leave it alone.
if mountpoint -q "$USB_MOUNT"; then
    if [[ -f "$USB_MOUNT/cartridge.json" ]]; then
        say "Cartridge already mounted at $USB_MOUNT."
        exit 0
    fi
    say "$USB_MOUNT is mounted, but cartridge.json was not found there."
    say "Not unmounting an existing filesystem automatically."
    exit 2
fi

# Search USB/removable partitions rather than assuming a fixed name such as /dev/sda1.
while read -r device kind transport removable filesystem; do
    [[ "$kind" == "part" ]] || continue
    [[ "$transport" == "usb" || "$removable" == "1" ]] || continue
    [[ -n "$device" && -b "$device" ]] || continue

    say "Trying removable partition $device${filesystem:+ ($filesystem)}..."
    mounted=0
    if [[ "$filesystem" == "ntfs" ]]; then
        sudo mount -t ntfs3 -o rw "$device" "$USB_MOUNT" && mounted=1 || true
    fi
    if [[ "$mounted" -eq 0 ]]; then
        sudo mount -o rw "$device" "$USB_MOUNT" && mounted=1 || true
    fi
    if [[ "$mounted" -eq 1 ]]; then
        if [[ -f "$USB_MOUNT/cartridge.json" ]]; then
            say "Cartridge mounted successfully at $USB_MOUNT."
            exit 0
        fi

        say "No cartridge.json found on $device; unmounting this candidate."
        sudo umount "$USB_MOUNT" || true
    fi
done < <(lsblk -rpn -o NAME,TYPE,TRAN,RM,FSTYPE)

say "ERROR: No removable USB partition containing cartridge.json was found."
say "Insert a prepared EmuStation cartridge and try again."
exit 1
