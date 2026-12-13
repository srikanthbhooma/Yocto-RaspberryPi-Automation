#!/usr/bin/env bash

set -euo pipefail

# Global configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

YOCTO_ROOT="$HOME/yocto_rpi"
POKY_DIR="$YOCTO_ROOT/poky"

CONFIG_FILE="$PROJECT_DIR/config/raspberrypi4-build.conf"

initialize_build()
{
    echo "===== Initializing Yocto Build Environment ====="

    cd "$POKY_DIR"

    set +u
    source oe-init-build-env build
    set -u

    pwd
    bitbake --version
}

configure_layers()
{
    echo "===== Configuring Yocto Layers ====="

    bitbake-layers add-layer ../meta-raspberrypi
    bitbake-layers add-layer ../meta-openembedded/meta-oe
    bitbake-layers add-layer ../meta-openembedded/meta-python
    bitbake-layers add-layer ../meta-openembedded/meta-multimedia
    bitbake-layers add-layer ../meta-openembedded/meta-networking

    bitbake-layers show-layers
}

configure_machine()
{
    echo "===== Configuring Raspberry Pi 4 Model B ====="

    cp "$CONFIG_FILE" conf/raspberrypi4-build.conf

    if ! grep -Fxq 'require conf/raspberrypi4-build.conf' conf/local.conf; then

        printf '\nrequire conf/raspberrypi4-build.conf\n' \
            >> conf/local.conf
    fi

    cat conf/raspberrypi4-build.conf
}

validate_configuration()
{
    echo "===== Validating Yocto Configuration ====="

    bitbake -p

    echo "Configuration validation completed successfully"
}

main()
{
    echo "===== Yocto Configuration Started ====="

    if [[ ! -f "$CONFIG_FILE" ]]; then
        echo "ERROR: Configuration file not found."
        exit 1
    fi

    if [[ "${1:-}" == "--dry-run" ]]; then
        echo "Poky directory: $POKY_DIR"
        echo "Configuration file: $CONFIG_FILE"

        cat "$CONFIG_FILE"

        echo "Dry run completed. No build configuration modified."
        return 0
    fi

    if [[ "${GITHUB_ACTIONS:-}" != "true" ||
          "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then
        echo "ERROR: Configuration is restricted to GitHub-hosted runners."
        exit 1
    fi

    if [[ ! -f "$POKY_DIR/oe-init-build-env" ]]; then
        echo "ERROR: Poky source directory not found."
        exit 1
    fi

    initialize_build
    configure_layers
    configure_machine
    validate_configuration

    echo "===== Yocto Configuration Completed ====="
}

main "$@"
