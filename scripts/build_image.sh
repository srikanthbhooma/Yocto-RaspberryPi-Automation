#!/usr/bin/env bash

set -euo pipefail

# Global configuration
YOCTO_ROOT="$HOME/yocto_rpi"
POKY_DIR="$YOCTO_ROOT/poky"

IMAGE_NAME="core-image-base"
TARGET_MACHINE="raspberrypi4"

BUILD_LOG="$HOME/yocto-build.log"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

REPORT_DIR="${GITHUB_WORKSPACE:-$PROJECT_DIR}/build-reports"

initialize_build()
{
    echo "===== Initializing Yocto Environment ====="

    cd "$POKY_DIR"

    set +u
    source oe-init-build-env build
    set -u

    pwd

    bitbake --version
}

build_image()
{
    echo "===== Starting Yocto Image Build ====="

    echo "Target machine: $TARGET_MACHINE"
    echo "Image recipe: $IMAGE_NAME"

    date
    df -h /

    START_TIME=$(date +%s)

    bitbake "$IMAGE_NAME" 2>&1 | tee "$BUILD_LOG"

    END_TIME=$(date +%s)

    DURATION=$((END_TIME - START_TIME))

    echo "===== Yocto Image Build Completed ====="

    date
}

generate_build_report()
{
    echo "===== Generating Build Duration Report ====="

    mkdir -p "$REPORT_DIR"

    {
        echo "Target machine: $TARGET_MACHINE"
        echo "Image recipe: $IMAGE_NAME"

        echo "Build duration in seconds: $DURATION"

        printf "Build duration: %02dh %02dm %02ds\n" \
            "$((DURATION / 3600))" \
            "$((DURATION % 3600 / 60))" \
            "$((DURATION % 60))"

    } | tee "$REPORT_DIR/build-duration.txt"

    df -h /
}

main()
{
    echo "===== Yocto Build Automation Started ====="

    if [[ "${1:-}" == "--dry-run" ]]; then

        echo "Target machine: $TARGET_MACHINE"
        echo "Image recipe: $IMAGE_NAME"
        echo "Poky directory: $POKY_DIR"
        echo "Build log: $BUILD_LOG"
        echo "Report directory: $REPORT_DIR"

        echo "Build command: bitbake $IMAGE_NAME"

        echo "Dry run completed. No image compilation started."

        return 0
    fi

    if [[ "${GITHUB_ACTIONS:-}" != "true" ||
          "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then

        echo "ERROR: Image compilation is restricted to GitHub-hosted runners."

        exit 1
    fi

    if [[ ! -f "$POKY_DIR/oe-init-build-env" ]]; then

        echo "ERROR: Poky source directory not found."

        exit 1
    fi

    if [[ ! -f "$POKY_DIR/build/conf/local.conf" ]]; then

        echo "ERROR: Yocto build configuration not found."

        exit 1
    fi

    initialize_build

    build_image

    generate_build_report

    echo "===== Yocto Build Automation Completed ====="
}

main "$@"
