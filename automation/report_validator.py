from pathlib import Path
import sys


class ReportValidator:

    def __init__(self, report_dir):
        self.report_dir = Path(report_dir)

        self.required_files = [
            "local.conf",
            "bblayers.conf",
            "build-summary.txt",
            "cache-size.txt",
            "source-versions.txt",
            "SHA256SUMS.txt"
        ]

    def validate_directory(self):

        if not self.report_dir.is_dir():
            print("ERROR: Report directory not found")
            return False

        print("PASS: Report directory exists")
        return True

    def validate_files(self):

        status = True

        for filename in self.required_files:

            file_path = self.report_dir / filename

            if file_path.is_file() and file_path.stat().st_size > 0:
                print(f"PASS: {filename}")

            else:
                print(f"FAIL: {filename}")
                status = False

        return status

    def run(self):

        print("===== YOCTO REPORT VALIDATION =====")

        if not self.validate_directory():
            return False

        result = self.validate_files()

        if result:
            print("All required reports validated successfully")
        else:
            print("Report validation failed")

        return result


def main():

    if len(sys.argv) != 2:
        print("Usage: python3 report_validator.py <report_directory>")
        return 1

    validator = ReportValidator(sys.argv[1])

    if validator.run():
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
