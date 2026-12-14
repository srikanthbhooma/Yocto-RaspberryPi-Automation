
#!/usr/bin/env bash

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

FIRMWARE_DIR="${1:-$PROJECT_DIR/firmware}"

MAX_TIME=3600
MAX_ATTEMPTS=2

validate_files()
{
    echo "===== Validating Files Before Transfer ====="

    cd "$FIRMWARE_DIR"

    shopt -s nullglob

    images=(core-image-base-*.wic.bz2)
    maps=(core-image-base-*.wic.bmap)

    if [[ "${#images[@]}" -ne 1 ||
          "${#maps[@]}" -ne 1 ]]; then

        echo "ERROR: Expected exactly one image and one block map."
        exit 1
    fi

    IMAGE="${images[0]}"
    BMAP="${IMAGE%.bz2}.bmap"
    MANIFEST="SHA256SUMS.txt"

    if [[ "${maps[0]}" != "$BMAP" ]]; then
        echo "ERROR: Block map filename does not match image."
        exit 1
    fi

    if [[ ! "$IMAGE" =~ ^core-image-base-[A-Za-z0-9._+-]+\.wic\.bz2$ ]]; then
        echo "ERROR: Unsupported firmware filename."
        exit 1
    fi

    for file in "$IMAGE" "$BMAP" "$MANIFEST"; do

        if [[ ! -f "$file" || ! -s "$file" || -L "$file" ]]; then

            echo "ERROR: Missing or invalid file: $file"
            exit 1

        fi

    done

    if (( $(stat -c%s "$IMAGE") > 512 * 1024 * 1024 ||
          $(stat -c%s "$BMAP") > 4 * 1024 * 1024 ||
          $(stat -c%s "$MANIFEST") > 65536 )); then

        echo "ERROR: File exceeds receiver size limit."
        exit 1

    fi

    if ! sha256sum "$IMAGE" "$BMAP" | cmp -s - "$MANIFEST"; then

        echo "ERROR: Firmware manifest mismatch."
        exit 1

    fi

    sha256sum -c "$MANIFEST"

    echo "Firmware validation: PASS"
}

transfer_file()
{
    local file="$1"
    local checksum
    local attempt
    local start_time
    local end_time

    checksum=$(sha256sum "$file" | awk '{print $1}')

    echo
    echo "===== Transferring $file ====="

    ls -lh "$file"

    echo "SHA256: $checksum"

    for ((attempt=1; attempt<=MAX_ATTEMPTS; attempt++)); do

        echo "Transfer attempt: $attempt/$MAX_ATTEMPTS"

        start_time=$(date +%s)

        if printf 'Authorization: Bearer %s\nX-SHA256: %s\n' \
            "$TRANSFER_TOKEN" \
            "$checksum" | \
            curl --noproxy '*' \
                --fail-with-body \
                --connect-timeout 15 \
                --max-time "$MAX_TIME" \
                --header @- \
                --data-binary @"$file" \
                "http://$RECEIVER_IP:8765/upload/$file"
        then

            end_time=$(date +%s)

            echo "Transfer successful: $file"
            echo "Duration: $((end_time - start_time)) seconds"

            return 0

        fi

        echo "WARNING: Transfer attempt failed."

        if (( attempt < MAX_ATTEMPTS )); then
            sleep 10
        fi

    done

    echo "ERROR: File transfer failed: $file"

    return 1
}

main()
{
    echo "===== PRIVATE FIRMWARE TRANSFER ====="

    : "${RECEIVER_IP:?Receiver IP is missing}"
    : "${TRANSFER_TOKEN:?Transfer token is missing}"

    validate_files

    transfer_file "$IMAGE"

    transfer_file "$BMAP"

    transfer_file "$MANIFEST"

    echo
    echo "===== ALL FIRMWARE FILES TRANSFERRED ====="
    echo "Private firmware transfer: PASS"
}

main "$@"
