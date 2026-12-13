from pathlib import Path
import hashlib
import re
import sys


class ChecksumValidator:

    def __init__(self, checksum_file):

        self.checksum_file = Path(checksum_file)
        self.firmware_dir = self.checksum_file.parent
        self.passed = 0
        self.failed = 0

    def calculate_checksum(self, file_path):

        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:

            while True:

                chunk = file.read(65536)

                if not chunk:
                    break

                sha256.update(chunk)

        return sha256.hexdigest()

    def validate_checksums(self):

        try:
            lines = self.checksum_file.read_text(
                encoding="utf-8"
            ).splitlines()

        except (OSError, UnicodeError) as error:
            print(f"ERROR: {error}")
            return False

        if not lines:
            print("ERROR: Checksum file is empty")
            return False

        for line in lines:

            match = re.fullmatch(
                r"([0-9a-fA-F]{64}) [ *](.+)", line
            )

            if not match:
                print("FAIL: Invalid checksum entry")
                self.failed += 1
                continue

            expected = match.group(1).lower()
            filename = match.group(2)

            if (Path(filename).name != filename
                    or filename in (".", "..")):

                print(f"FAIL: Invalid filename: {filename}")
                self.failed += 1
                continue

            file_path = self.firmware_dir / filename

            if not file_path.is_file() or file_path.is_symlink():

                print(f"FAIL: File not found or invalid: {filename}")
                self.failed += 1
                continue

            try:
                actual = self.calculate_checksum(file_path)

            except OSError as error:
                print(f"FAIL: {error}")
                self.failed += 1
                continue

            if actual == expected:

                print(f"PASS: {filename}")
                self.passed += 1

            else:

                print(f"FAIL: Checksum mismatch: {filename}")
                self.failed += 1

        return self.failed == 0 and self.passed > 0

    def display_report(self):

        print()
        print("===== CHECKSUM VALIDATION SUMMARY =====")

        print(f"Passed files : {self.passed}")
        print(f"Failed files : {self.failed}")

    def run(self):

        self.passed = 0
        self.failed = 0

        print("===== FIRMWARE CHECKSUM VALIDATION =====")

        result = self.validate_checksums()

        self.display_report()

        return result


def main():

    if len(sys.argv) != 2:

        print("Usage: python3 checksum_validator.py <checksum_file>")
        return 1

    validator = ChecksumValidator(sys.argv[1])

    if validator.run():
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
