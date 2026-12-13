#!/usr/bin/env bash

set -euo pipefail

# Global configuration
YOCTO_ROOT="$HOME/yocto_rpi"
POKY_DIR="$YOCTO_ROOT/poky"

TARGET_MACHINE="raspberrypi4"
IMAGE_NAME="core-image-base"

DEPLOY_DIR="$POKY_DIR/build/tmp/deploy/images/$TARGET_MACHINE"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

FIRMWARE_DIR="${GITHUB_WORKSPACE:-$PROJECT_DIR}/firmware"

validate_firmware()
{
    echo "===== Validating Generated Firmware ====="

    if [[ ! -d "$DEPLOY_DIR" ]]; then
        echo "ERROR: Firmware deployment directory not found."
        exit 1
    fi

    cd "$DEPLOY_DIR"

    shopt -s nullglob

    images=("$IMAGE_NAME"-*.wic.bz2)

    if [[ "${#images[@]}" -eq 0 ]]; then
        echo "ERROR: No firmware images found."
        exit 1
    fi

    mkdir -p "$FIRMWARE_DIR"

    local count=0

    for image in "${images[@]}"; do

        # Ignore symbolic links
        if [[ -L "$image" ]]; then
            continue
        fi

        bmap="${image%.bz2}.bmap"

        echo "Checking image: $image"

        if [[ ! -s "$image" ]]; then
            echo "ERROR: Firmware image is empty."
            exit 1
        fi

        if [[ ! -s "$bmap" ]]; then
            echo "ERROR: Block mapping file is missing or empty."
            exit 1
        fi

        echo "Testing compressed image integrity"

        bzip2 -t "$image"

        echo "Copying validated firmware"

        cp "$image" "$bmap" "$FIRMWARE_DIR/"

        count=$((count + 1))

    done

    if [[ "$count" -eq 0 ]]; then
        echo "ERROR: No regular firmware images validated."
        exit 1
    fi

    echo "Validated firmware images: $count"
}

generate_checksums()
{
    echo "===== Generating SHA-256 Checksums ====="

    cd "$FIRMWARE_DIR"

    sha256sum *.wic.bz2 *.wic.bmap > SHA256SUMS.txt

    cat SHA256SUMS.txt
}

verify_checksums()
{
    echo "===== Verifying SHA-256 Checksums ====="

    cd "$FIRMWARE_DIR"

    sha256sum -c SHA256SUMS.txt

    ls -lh
}

main()
{
    echo "===== Firmware Validation Started ====="

    if [[ "${1:-}" == "--dry-run" ]]; then

        echo "Target machine: $TARGET_MACHINE"
        echo "Image recipe: $IMAGE_NAME"
        echo "Deployment directory: $DEPLOY_DIR"
        echo "Firmware directory: $FIRMWARE_DIR"

        echo "Validation operations:"
        echo "1. Check firmware files"
        echo "2. Check file sizes"
        echo "3. Test compressed image integrity"
        echo "4. Copy firmware"
        echo "5. Generate SHA-256 checksums"
        echo "6. Verify checksums"

        echo "Dry run completed. No firmware files modified."

        return 0
    fi

    if [[ "${GITHUB_ACTIONS:-}" != "true" ||
          "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then

        echo "ERROR: Firmware validation is restricted to GitHub-hosted runners."

        exit 1
    fi

    validate_firmware

    generate_checksums

    verify_checksums

    echo "===== Firmware Validation Completed ====="
}

main "$@"
