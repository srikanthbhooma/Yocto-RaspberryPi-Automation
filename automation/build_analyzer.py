from pathlib import Path
import re
import sys


class BuildAnalyzer:

    def __init__(self, log_file):

        self.log_file = Path(log_file)
        self.content = ""
        self.total_tasks = 0
        self.reused_tasks = 0
        self.warnings = 0
        self.errors = 0
        self.build_success = False

    def read_log(self):

        try:
            self.content = self.log_file.read_text(
                encoding="utf-8"
            )

        except (OSError, UnicodeError) as error:
            print(f"ERROR: {error}")
            return False

        return True

    def analyze_tasks(self):

        pattern = (
            r"Tasks Summary: Attempted (\d+) tasks "
            r"of which (\d+) didn't need to be rerun"
        )

        match = re.search(pattern, self.content)

        if not match:
            print("ERROR: Task summary not found")
            return False

        self.total_tasks = int(match.group(1))
        self.reused_tasks = int(match.group(2))

        return True

    def analyze_messages(self):

        for line in self.content.splitlines():

            if line.startswith("WARNING:"):
                self.warnings += 1

            elif line.startswith("ERROR:"):
                self.errors += 1

    def analyze_status(self):

        self.build_success = (
            "all succeeded" in self.content
            and self.errors == 0
        )

    def display_report(self):

        print("===== YOCTO BUILD ANALYSIS =====")

        print(f"Total tasks     : {self.total_tasks}")
        print(f"Tasks reused    : {self.reused_tasks}")
        print(f"Warning messages: {self.warnings}")
        print(f"Error messages  : {self.errors}")

        if self.build_success:
            print("Build status    : SUCCESS")

        else:
            print("Build status    : NOT CONFIRMED")

    def run(self):

        if not self.read_log():
            return False

        if not self.analyze_tasks():
            return False

        self.analyze_messages()
        self.analyze_status()
        self.display_report()

        return self.build_success


def main():

    if len(sys.argv) != 2:
        print("Usage: python3 build_analyzer.py <log_file>")
        return 1

    analyzer = BuildAnalyzer(sys.argv[1])

    if analyzer.run():
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
