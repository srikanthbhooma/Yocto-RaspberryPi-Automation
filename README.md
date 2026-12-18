# Yocto Raspberry Pi Build and Test Automation

An end-to-end Embedded Linux automation project that builds, validates and privately delivers a custom Yocto Linux image for Raspberry Pi 4 Model B using GitHub Actions, Bash and Python. The generated image was successfully flashed to a physical board and verified through Ethernet, Wi-Fi, SSH and Bluetooth tests.

**Status:** Completed for the defined project scope — cloud build, automated validation, private firmware delivery and hardware bring-up.

## Project objectives

- Offload resource-intensive Yocto compilation from a local laptop to GitHub-hosted Linux runners.
- Make builds repeatable using version-controlled configuration and modular Bash scripts.
- Automate firmware integrity checks, report collection, build analysis and software tests.
- Deliver validated firmware privately without publishing the binary as a public GitHub artifact.
- Verify the generated operating system on real Raspberry Pi hardware.

## System architecture

```mermaid
flowchart TD
    A["GitHub repository"] --> B["GitHub Actions: yocto-build.yml"]
    B --> C["Ubuntu 22.04 runner"]
    C --> D["Environment setup and source download"]
    D --> E["Configure Yocto and parse recipes"]
    E --> F{"Validation only?"}
    F -->|Yes| G["Configuration validation complete"]
    F -->|No| H["BitBake: core-image-base"]
    H --> I["Bash firmware checks and build reports"]
    I --> J["Python report, build, cache and checksum validation"]
    J --> K["Private Tailscale transfer"]
    J --> L["GitHub build-report artifact"]
    K --> M["Local WSL firmware receiver"]
    M --> N["Manual SD card flashing"]
    N --> O["Raspberry Pi boot and runtime tests"]
    A --> P["Python automation test workflow"]
    P --> Q["Pytest and HTML test-report artifact"]
```

YAML orchestrates the pipeline, Bash executes system and build commands, BitBake constructs the embedded Linux image, and Python analyzes and validates outputs. The CI workflow tests automation changes; the manually triggered build workflow delivers firmware. SD card flashing and hardware verification are manual stages, not automated deployment.

## Target and build configuration

| Parameter | Configuration |
|---|---|
| Target hardware | Raspberry Pi 4 Model B |
| Yocto release | Scarthgap (5.0 LTS) |
| Distribution | Poky |
| Machine | `raspberrypi4` |
| Target architecture | 32-bit ARM (armv7l) |
| Image recipe | `core-image-base` |
| Verified kernel | Linux 6.6.63-v7l |
| Build runner | GitHub-hosted Ubuntu 22.04 |
| Build parallelism | 4 BitBake threads; `make -j 4` |
| Image output | `.wic.bz2` and `.wic.bmap` |
| Network components | Ethernet, Wi-Fi, OpenSSH and BlueZ |
| Configuration | [config/raspberrypi4-build.conf](config/raspberrypi4-build.conf) |

Yocto sources: Poky, meta-raspberrypi and meta-openembedded, all on the Scarthgap branch. Eight metadata layers were configured.

## Repository structure

```text
.github/workflows/   Build, environment, Python tests, transfer and cache diagnostics
scripts/             Modular Bash automation
config/              Raspberry Pi Yocto build configuration
automation/          Python analyzers, validators and firmware receiver
tests/               Pytest unit tests
requirements.txt     Python testing dependencies
README.md            Project documentation
```

### Bash automation modules

| Script | Responsibility |
|---|---|
| [check_environment.sh](scripts/check_environment.sh) | Check OS, CPU, memory and storage |
| [setup_environment.sh](scripts/setup_environment.sh) | Install dependencies and optimize GitHub runner disk space |
| [download_sources.sh](scripts/download_sources.sh) | Download Yocto and BSP source repositories |
| [configure_yocto.sh](scripts/configure_yocto.sh) | Initialize BitBake, configure layers and validate recipes |
| [build_image.sh](scripts/build_image.sh) | Compile the Linux image and measure build duration |
| [validate_firmware.sh](scripts/validate_firmware.sh) | Verify image size, compression integrity and SHA-256 checksums |
| [collect_reports.sh](scripts/collect_reports.sh) | Collect build configuration, source versions, summaries and cache statistics |
| [transfer_firmware.sh](scripts/transfer_firmware.sh) | Verify and privately deliver firmware and checksum manifest |

### Python automation modules

| Module | Responsibility |
|---|---|
| [report_validator.py](automation/report_validator.py) | Verify required reports exist and are nonempty |
| [build_analyzer.py](automation/build_analyzer.py) | Analyze attempted/reused tasks, warnings, errors and build status |
| [cache_analyzer.py](automation/cache_analyzer.py) | Analyze shared-state cache hits, misses and match rates |
| [checksum_validator.py](automation/checksum_validator.py) | Validate SHA-256 checksums against firmware files |
| [firmware_receiver.py](automation/firmware_receiver.py) | Receive authenticated uploads in chunks and verify incoming SHA-256 checksums |

## CI/CD execution

### 1. Continuous integration

The Python automation test workflow verifies Bash and Python syntax, runs Pytest and uploads a self-contained HTML test report. Relevant repository changes can trigger it automatically.

| Test suite | Passed |
|---|---:|
| Report validator | 7/7 |
| Build analyzer | 10/10 |
| Cache analyzer | 10/10 |
| Checksum validator | 10/10 |
| **Total** | **37/37** |

All 37 unit tests passed locally in WSL and on GitHub Actions. These tests cover the four Python analysis/validation modules; firmware receiver integration and physical board tests were performed separately.

[View Python automation CI run](https://github.com/srikanthbhooma/Yocto-RaspberryPi-Automation/actions/runs/49139093514)

### 2. Build and continuous delivery

The [Yocto build workflow](.github/workflows/yocto-build.yml) is started manually from the repository's **Actions → Yocto Raspberry Pi Build → Run workflow** menu.

- `validate_only: true` (default): prepares the environment, downloads the sources and validates the configuration without compiling the image.
- `validate_only: false`: performs the complete build, Bash and Python validation, report collection and private firmware delivery.

The build workflow executes the scripts in sequence and stops normal downstream execution if a required step fails. Build reports are uploaded as GitHub Actions artifacts. Firmware is delivered through a private network rather than published as a public binary artifact.

### Private firmware delivery

The GitHub runner connects to Tailscale and uses the transfer script to send the generated compressed WIC image, block map and checksum manifest to the local receiver. The receiver uses token authentication, 64 KiB chunks and SHA-256 validation, with a 512 MiB maximum image size.

Required GitHub Actions repository secrets (values must never be committed):

- `TAILSCALE_AUTHKEY`
- `TAILSCALE_RECEIVER_IP`
- `FIRMWARE_TRANSFER_TOKEN`

For a full build, keep the authorized Tailscale-connected laptop awake and start the receiver in WSL (after configuring the matching private token and the restricted network access):

```bash
python3 automation/firmware_receiver.py "$(tailscale ip -4)" firmware
```

The receiver creates a firmware build directory under `/mnt/d/Yocto_Automation/firmware/`. Stop it after transfer and verification. This is a project-specific Windows/WSL storage path.

Integration tests confirmed a successful 80 MiB sample transfer, rejection of unauthorized uploads (HTTP 401), rejection of an incorrect checksum (HTTP 422), and preservation of the previously verified file.

## Run Python tests locally

From the repository root in a Linux or WSL terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v --html=test-report.html --self-contained-html
```

Open the generated `test-report.html` in a browser. On WSL:

```bash
explorer.exe "$(wslpath -w "$PWD/test-report.html")"
```

## Verified build and delivery results

Final integrated full build (build #15, before the CDN mirror change):

| Metric | Observed result |
|---|---:|
| Configuration recipe parsing | 2,845 recipes; 0 errors |
| BitBake tasks attempted | 5,685; all succeeded |
| Compilation duration | 2 h 58 min 28 s |
| Build warnings | 3 recoverable source-fetch warnings |
| Build errors | 0 |
| Download cache | 7.8 GiB (reported as 7.8G) |
| Sstate cache | 3.5 GiB (reported as 3.5G) |
| Compressed firmware | Approximately 68 MiB |
| Private transfer | Image, block map and manifest received |
| Firmware validation | Both firmware files passed SHA-256 and image compression check |

Build reports contain the exact source revisions, configuration, duration, build summary, cache sizes and validation output.

[View final integrated build run](https://github.com/srikanthbhooma/Yocto-RaspberryPi-Automation/actions/runs/49235892626)

### Shared-state cache optimization

The final full build had zero cache hits out of 2,629 requested shared-state objects. A separate diagnostic identified HTTP 403 responses from the original mirror and tested an alternative jsDelivr CDN mirror. The diagnostic successfully restored 12/12 requested objects for `zlib-native` using a setscene-only test. The CDN was then configured in the repository. A subsequent full-image build was not performed to measure the resulting time savings.

## Raspberry Pi hardware verification

The validated WIC image was decompressed and flashed to a microSD card using Raspberry Pi Imager on Windows. The Raspberry Pi successfully booted the generated Yocto image.

| Test | Verified result |
|---|---|
| Board boot | PASS — Yocto/Poky login and Linux 6.6.63-v7l |
| Storage | PASS — ext4 root filesystem mounted read/write |
| Ethernet | PASS — 100 Mbps full duplex; direct static-IP link; 0% ping loss |
| Wired SSH | PASS — remote shell from WSL |
| Wi-Fi scanning and authentication | PASS — mobile hotspot, WPA2-PSK |
| Wi-Fi DHCP, DNS and internet | PASS — acquired IP and reached gateway, public IP and domain |
| Wireless SSH | PASS — remote shell from WSL over Wi-Fi |
| Wi-Fi file transfer | PASS — 10 MiB SCP transfer, matching SHA-256 digest |
| Network persistence | PASS — Ethernet and Wi-Fi verified after reboot |
| Bluetooth | PASS — controller and firmware initialized, phone paired and bonded |
| Bluetooth link | PASS — L2CAP echo test, 4/4 replies and 0% loss before and after reboot |

Network persistence was configured on the running board using its SysVinit networking scripts and `/etc/network/interfaces`; these device-specific settings were not baked into the image.

## Problems, debugging and solutions

| Problem | Debugging method | Resolution / verified result |
|---|---|---|
| Invalid YAML or script syntax | Workflow logs and Bash syntax checks | Corrected workflow structure and modularized scripts |
| Yocto WebSocket compatibility | Version check and hash-server errors | Installed and verified websockets 13.1 |
| Restricted firmware license flag | BitBake dependency and license diagnostics | Accepted the required build license flag; public redistribution not assumed |
| Source-fetch warnings | BitBake logs | Mirror fallback allowed the build to succeed |
| No Sstate cache hits | Effective configuration, mirror HTTP and setscene diagnostics | CDN restored all 12 objects in the targeted test |
| Python package installation blocked in Ubuntu | Externally managed environment error | Used an isolated virtual environment and installed requirements |
| USB write failure in WSL | `dd` error, `dmesg` USB resets and I/O errors | Used native Windows Raspberry Pi Imager; image booted successfully |
| No Ethernet connectivity | Carrier, speed, IP and ping checks | Reconnected cable and configured compatible static addresses |
| Wi-Fi four-way handshake failure | `wpa_cli`, `iw`, debug logs and PSK comparison | Corrected derived PSK for the mobile hotspot; authentication completed |
| Wi-Fi lost after reboot | Examined init system, network configuration and DHCP processes | Configured persistent supplicant and automatic networking; verified after reboot |
| OBEX tools missing | Checked installed Bluetooth tools and services | Verified Bluetooth pairing and L2CAP connectivity instead; OBEX file transfer not implemented |

## Project scope and limitations

- Completed: cloud builds, automated software testing, Bash/Python validation, private firmware delivery, manual flashing and selected network/Bluetooth hardware verification.
- Not part of the completed scope: UART protocol testing, additional USB/peripheral validation, audio, Bluetooth OBEX/PAN transfer, automated hardware deployment and Jenkins migration.
- The office guest Wi-Fi failed authentication; Wi-Fi functionality was verified using a mobile hotspot instead.
- The debug-enabled Poky reference image is for development and laboratory testing. Production use requires hardened authentication and image configuration. Private transfer does not establish redistribution rights for licensed firmware.

## Author

**Srikanth Bhooma**

Embedded Linux · Yocto Project · Raspberry Pi · Bash · Python · GitHub Actions · CI/CD Automation
