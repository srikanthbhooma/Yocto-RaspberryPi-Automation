import hashlib

from automation.checksum_validator import ChecksumValidator


def create_sample_firmware(tmp_path):

    firmware = tmp_path / "test_image.bin"

    firmware.write_bytes(b"Sample Raspberry Pi firmware")

    checksum = hashlib.sha256(
        firmware.read_bytes()
    ).hexdigest()

    checksum_file = tmp_path / "SHA256SUMS.txt"

    checksum_file.write_text(
        f"{checksum}  test_image.bin\n"
    )

    return firmware, checksum_file


def test_checksum_calculation(tmp_path):

    firmware, checksum_file = create_sample_firmware(
        tmp_path
    )

    validator = ChecksumValidator(checksum_file)

    expected = hashlib.sha256(
        firmware.read_bytes()
    ).hexdigest()

    assert validator.calculate_checksum(firmware) == expected


def test_valid_checksum(tmp_path):

    firmware, checksum_file = create_sample_firmware(
        tmp_path
    )

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is True
    assert validator.passed == 1
    assert validator.failed == 0


def test_modified_firmware(tmp_path):

    firmware, checksum_file = create_sample_firmware(
        tmp_path
    )

    firmware.write_bytes(b"Modified firmware data")

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is False
    assert validator.failed == 1


def test_missing_firmware(tmp_path):

    firmware, checksum_file = create_sample_firmware(
        tmp_path
    )

    firmware.unlink()

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is False
    assert validator.failed == 1


def test_missing_checksum_file(tmp_path):

    validator = ChecksumValidator(
        tmp_path / "missing_SHA256SUMS.txt"
    )

    assert validator.run() is False


def test_empty_checksum_file(tmp_path):

    checksum_file = tmp_path / "SHA256SUMS.txt"

    checksum_file.write_text("")

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is False


def test_invalid_checksum_format(tmp_path):

    checksum_file = tmp_path / "SHA256SUMS.txt"

    checksum_file.write_text("Invalid checksum data")

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is False
    assert validator.failed == 1


def test_invalid_filename(tmp_path):

    checksum_file = tmp_path / "SHA256SUMS.txt"

    checksum_file.write_text(
        f"{'0' * 64}  ../test_image.bin\n"
    )

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is False
    assert validator.failed == 1


def test_multiple_firmware_files(tmp_path):

    image1 = tmp_path / "image1.bin"
    image2 = tmp_path / "image2.bin"

    image1.write_bytes(b"Firmware image one")
    image2.write_bytes(b"Firmware image two")

    checksum1 = hashlib.sha256(
        image1.read_bytes()
    ).hexdigest()

    checksum2 = hashlib.sha256(
        image2.read_bytes()
    ).hexdigest()

    checksum_file = tmp_path / "SHA256SUMS.txt"

    checksum_file.write_text(
        f"{checksum1}  image1.bin\n"
        f"{checksum2}  image2.bin\n"
    )

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is True
    assert validator.passed == 2
    assert validator.failed == 0


def test_repeated_validation(tmp_path):

    firmware, checksum_file = create_sample_firmware(
        tmp_path
    )

    validator = ChecksumValidator(checksum_file)

    assert validator.run() is True
    assert validator.run() is True

    assert validator.passed == 1
    assert validator.failed == 0
