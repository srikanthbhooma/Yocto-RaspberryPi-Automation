# Yocto Raspberry Pi Build and Test Automation

## Project Overview

An automated Embedded Linux build and testing framework for Raspberry Pi 4 Model B using the Yocto Project, Bash scripting, Python Object-Oriented Programming, Pytest, and GitHub Actions.

The project automates build environment preparation, source code downloading, target configuration, Linux image compilation, firmware integrity verification, build report analysis, and software testing.

## Technologies Used

- Yocto Project — Scarthgap 5.0 LTS
- BitBake
- Embedded Linux
- Raspberry Pi 4 Model B
- Bash scripting
- Python OOP
- Pytest
- Pytest HTML
- Git and GitHub
- GitHub Actions CI/CD
- SHA-256 firmware verification

## Target Configuration

| Parameter | Configuration |
|---|---|
| Target board | Raspberry Pi 4 Model B |
| Machine | raspberrypi4 |
| Distribution | Poky |
| Image recipe | core-image-base |
| Target architecture | ARM 32-bit |
| Build environment | Ubuntu 22.04 |
| Image format | wic.bz2 |
| Block mapping format | wic.bmap |

## Project Features

- Automated cloud build environment preparation.
- Automatic downloading of Poky, Raspberry Pi BSP, and OpenEmbedded layers.
- Modular Raspberry Pi build configuration.
- Seven reusable Bash automation scripts.
- Validation-only workflow to avoid unnecessary compilation.
- Automated Linux image compilation and build-duration measurement.
- Shared-state mirror configuration.
- Firmware integrity verification using SHA-256.
- Automated build report collection.
- Four Python OOP modules for report and firmware analysis.
- 37 automated Pytest test cases.
- Self-contained HTML test report generation.
- Automatic Python testing through GitHub Actions.

## Bash Automation Modules

| Script | Function |
|---|---|
| check_environment.sh | Verify build environment |
| setup_environment.sh | Install dependencies and optimize cloud storage |
| download_sources.sh | Download Yocto sources |
| configure_yocto.sh | Configure target machine and layers |
| build_image.sh | Compile Linux image and measure duration |
| validate_firmware.sh | Verify firmware integrity |
| collect_reports.sh | Collect build reports |

## Python Automation Modules

| Module | Function |
|---|---|
| report_validator.py | Validate required report files |
| build_analyzer.py | Analyze build tasks, warnings and errors |
| cache_analyzer.py | Calculate shared-state cache hit rates |
| checksum_validator.py | Verify SHA-256 file integrity |

## Automated Testing

The project contains 37 automated test cases covering positive and negative scenarios.

| Test Suite | Test Cases | Result |
|---|---:|---|
| Report Validator | 7 | Passed |
| Build Analyzer | 10 | Passed |
| Cache Analyzer | 10 | Passed |
| Checksum Validator | 10 | Passed |
| Total | 37 | Passed |

All 37 tests have passed on both local WSL and GitHub-hosted Linux runners.

## CI/CD Workflows

### Yocto Raspberry Pi Build

Manually triggered workflow supporting configuration validation and full image compilation.

Validation-only mode is enabled by default.

### Python Automation Tests

Automatically triggered when relevant automation code, scripts, configuration files or test files are updated.

The workflow performs Bash syntax verification, Python syntax verification, automated testing and HTML report artifact generation.

## Running Tests Locally

1. Create a virtual environment using `python3 -m venv .venv`.
2. Activate it using `source .venv/bin/activate`.
3. Install dependencies using `python -m pip install -r requirements.txt`.
4. Execute tests using `python -m pytest -v`.
5. Generate an HTML report using `python -m pytest -v --html=test-report.html --self-contained-html`.

## Build Results

The original Yocto workflow successfully compiled the Raspberry Pi Linux image with 5,685 successful BitBake tasks.

The modular workflow successfully parsed 2,845 recipes with zero configuration parsing errors.

Actual shared-state mirror performance and full compilation using the modular workflow remain to be verified.

## Firmware Distribution

Firmware artifact uploads are disabled by default. Redistribution permissions must be reviewed before publishing firmware containing restricted-license components.

The debug-enabled image is intended for development and laboratory testing, not production deployment.

## Project Status

- [x] Yocto image compilation
- [x] GitHub Actions build automation
- [x] Modular Bash scripting
- [x] Cloud configuration validation
- [x] Python OOP automation
- [x] 37 automated test cases
- [x] HTML report generation
- [x] Python CI/CD integration
- [ ] Final integrated modular image build
- [ ] Shared-state cache performance verification
- [ ] Actual firmware checksum verification using Python
- [ ] Raspberry Pi 4 hardware boot and runtime testing

## Author

Srikanth Bhooma

Embedded Linux | Yocto | Python | Bash | CI/CD Automation# Yocto-RaspberryPi-Automation
Automated Yocto Linux image build and validation for Raspberry Pi 4 using GitHub Actions, Bash and Python
