#!/usr/bin/env bash

set -euo pipefail

# Global configuration
YOCTO_ROOT="$HOME/yocto_rpi"
POKY_DIR="$YOCTO_ROOT/poky"
BRANCH="scarthgap"

clone_poky()
{
    echo "===== Downloading Poky ====="

    mkdir -p "$YOCTO_ROOT"

    git clone --depth 1 -b "$BRANCH" \
        https://git.yoctoproject.org/poky \
        "$POKY_DIR"
}

clone_raspberrypi()
{
    echo "===== Downloading Raspberry Pi BSP ====="

    git clone --depth 1 -b "$BRANCH" \
        https://git.yoctoproject.org/meta-raspberrypi \
        "$POKY_DIR/meta-raspberrypi"
}

clone_openembedded()
{
    echo "===== Downloading OpenEmbedded Layers ====="

    git clone --depth 1 -b "$BRANCH" \
        https://git.openembedded.org/meta-openembedded \
        "$POKY_DIR/meta-openembedded"
}

verify_sources()
{
    echo "===== Poky ====="

    git -C "$POKY_DIR" branch --show-current
    git -C "$POKY_DIR" rev-parse HEAD

    echo "===== Raspberry Pi BSP ====="

    git -C "$POKY_DIR/meta-raspberrypi" branch --show-current
    git -C "$POKY_DIR/meta-raspberrypi" rev-parse HEAD

    echo "===== OpenEmbedded ====="

    git -C "$POKY_DIR/meta-openembedded" branch --show-current
    git -C "$POKY_DIR/meta-openembedded" rev-parse HEAD

    echo "===== Source Directory Size ====="

    du -sh "$YOCTO_ROOT"
}

main()
{
    echo "===== Yocto Source Download Started ====="

    if [[ "${1:-}" == "--dry-run" ]]; then
        echo "Branch: $BRANCH"
        echo "Workspace: $YOCTO_ROOT"
        echo "Poky: $POKY_DIR"
        echo "BSP: $POKY_DIR/meta-raspberrypi"
        echo "OE: $POKY_DIR/meta-openembedded"
        echo "Dry run completed. No sources downloaded."
        return 0
    fi

    if [[ "${GITHUB_ACTIONS:-}" != "true" ||
          "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then
        echo "ERROR: Source download is restricted to GitHub-hosted runners."
        exit 1
    fi

    clone_poky
    clone_raspberrypi
    clone_openembedded
    verify_sources

    echo "===== Source Download Completed ====="
}

main "$@"
