#!/usr/bin/env bash

set -euo pipefail

# Global configuration
YOCTO_ROOT="$HOME/yocto_rpi"
POKY_DIR="$YOCTO_ROOT/poky"
BUILD_DIR="$POKY_DIR/build"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

REPORT_DIR="${GITHUB_WORKSPACE:-$PROJECT_DIR}/build-reports"
FIRMWARE_DIR="${GITHUB_WORKSPACE:-$PROJECT_DIR}/firmware"

BUILD_LOG="$HOME/yocto-build.log"

collect_configuration()
{
    echo "===== Collecting Yocto Configuration ====="

    cp "$BUILD_DIR/conf/local.conf" "$REPORT_DIR/"

    cp "$BUILD_DIR/conf/bblayers.conf" "$REPORT_DIR/"

    cp "$BUILD_DIR/conf/raspberrypi4-build.conf" "$REPORT_DIR/"
}

collect_source_versions()
{
    echo "===== Collecting Source Versions ====="

    {
        echo "===== Poky ====="

        git -C "$POKY_DIR" rev-parse HEAD

        echo "===== Raspberry Pi BSP ====="

        git -C "$POKY_DIR/meta-raspberrypi" rev-parse HEAD

        echo "===== OpenEmbedded ====="

        git -C "$POKY_DIR/meta-openembedded" rev-parse HEAD

    } > "$REPORT_DIR/source-versions.txt"
}

collect_build_summary()
{
    echo "===== Collecting Build Summary ====="

    if [[ ! -s "$BUILD_LOG" ]]; then

        echo "ERROR: Build log missing or empty."

        exit 1
    fi

    grep -E 'Sstate summary|Tasks Summary|^WARNING:|^ERROR:|^Summary:' \
        "$BUILD_LOG" \
        > "$REPORT_DIR/build-summary.txt"

    cat "$REPORT_DIR/build-summary.txt"
}

collect_cache_sizes()
{
    echo "===== Collecting Cache Information ====="

    cd "$BUILD_DIR"

    {
        echo "===== Downloads Size ====="
        du -sh downloads

        echo "===== Sstate Cache Size ====="
        du -sh sstate-cache

        echo "===== Temporary Build Size ====="
        du -sh tmp

        echo "===== Cache Sizes in Bytes ====="
        du -sb downloads sstate-cache

        echo "===== Final Disk Space ====="
        df -h /

    } | tee "$REPORT_DIR/cache-size.txt"
}

collect_firmware_checksums()
{
    echo "===== Collecting Firmware Checksums ====="

    cp "$FIRMWARE_DIR/SHA256SUMS.txt" "$REPORT_DIR/"
}

verify_reports()
{
    echo "===== Verifying Generated Reports ====="

    local report

    local reports=(
        "local.conf"
        "bblayers.conf"
        "raspberrypi4-build.conf"
        "source-versions.txt"
        "build-summary.txt"
        "cache-size.txt"
        "build-duration.txt"
        "SHA256SUMS.txt"
    )

    for report in "${reports[@]}"; do

        if [[ ! -s "$REPORT_DIR/$report" ]]; then

            echo "ERROR: Missing or empty report: $report"

            exit 1
        fi

        echo "PASS: $report"

    done

    ls -lh "$REPORT_DIR"

    echo "All required reports verified successfully"
}

main()
{
    echo "===== Build Report Collection Started ====="

    if [[ "${1:-}" == "--dry-run" ]]; then

        echo "Build directory: $BUILD_DIR"
        echo "Build log: $BUILD_LOG"
        echo "Firmware directory: $FIRMWARE_DIR"
        echo "Report directory: $REPORT_DIR"

        echo "Report collection operations:"
        echo "1. Collect Yocto configuration"
        echo "2. Collect source versions"
        echo "3. Collect build summary"
        echo "4. Measure cache sizes"
        echo "5. Collect firmware checksums"
        echo "6. Verify all reports"

        echo "Dry run completed. No reports generated."

        return 0
    fi

    if [[ "${GITHUB_ACTIONS:-}" != "true" ||
          "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then

        echo "ERROR: Report collection is restricted to GitHub-hosted runners."

        exit 1
    fi

    mkdir -p "$REPORT_DIR"

    collect_configuration

    collect_source_versions

    collect_build_summary

    collect_cache_sizes

    collect_firmware_checksums

    verify_reports

    echo "===== Build Report Collection Completed ====="
}

main "$@"
