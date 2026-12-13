#!/usr/bin/env bash

set -euo pipefail

# Safety check: Allow only GitHub-hosted runners
if [[ "${GITHUB_ACTIONS:-}" != "true" ||
      "${RUNNER_ENVIRONMENT:-}" != "github-hosted" ]]; then

    echo "ERROR: This script must run on a GitHub-hosted runner."
    echo "Local system modification is not permitted."
    exit 1
fi

optimize_disk()
{
    echo "===== Initial Disk Space ====="
    df -h /

    echo "===== Optimizing Disk Space ====="

    sudo rm -rf /usr/local/lib/android
    sudo rm -rf /usr/share/dotnet
    sudo rm -rf /opt/ghc
    sudo rm -rf /usr/local/.ghcup

    sudo apt-get clean

    echo "===== Available Disk Space ====="
    df -h /
}

install_dependencies()
{
    echo "===== Installing Yocto Dependencies ====="

    sudo apt-get update

    sudo apt-get install -y \
        gawk wget git diffstat unzip texinfo \
        gcc build-essential chrpath socat cpio \
        python3 python3-pip python3-pexpect \
        xz-utils debianutils iputils-ping \
        python3-git python3-jinja2 python3-subunit \
        zstd liblz4-tool file locales libacl1 lz4 \
        bzip2
}

install_websockets()
{
    echo "===== Installing WebSockets ====="

    python3 -m pip install --user "websockets==13.1"

    python3 -c "import websockets; print(websockets.__version__)"
}

configure_locale()
{
    echo "===== Configuring Locale ====="

    sudo locale-gen en_US.UTF-8

    locale -a
}

main()
{
    echo "===== Yocto Environment Setup Started ====="

    optimize_disk
    install_dependencies
    install_websockets
    configure_locale

    echo "===== Environment Setup Completed ====="

    df -h /
}

main "$@"
