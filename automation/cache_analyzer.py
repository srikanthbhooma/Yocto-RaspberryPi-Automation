from pathlib import Path
import re
import sys


class CacheAnalyzer:

    def __init__(self, log_file):

        self.log_file = Path(log_file)
        self.content = ""

        self.wanted = 0
        self.local = 0
        self.mirrors = 0
        self.missed = 0
        self.current = 0

        self.match_percentage = 0
        self.complete_percentage = 0

    def read_log(self):

        try:
            self.content = self.log_file.read_text(
                encoding="utf-8"
            )

        except (OSError, UnicodeError) as error:
            print(f"ERROR: {error}")
            return False

        return True

    def analyze_cache(self):

        pattern = (
            r"Sstate summary:\s+"
            r"Wanted (\d+)\s+"
            r"Local (\d+)\s+"
            r"Mirrors (\d+)\s+"
            r"Missed (\d+)\s+"
            r"Current (\d+)\s+"
            r"\((\d+)% match,\s+"
            r"(\d+)% complete\)"
        )

        match = re.search(pattern, self.content)

        if not match:
            print("ERROR: Sstate summary not found")
            return False

        self.wanted = int(match.group(1))
        self.local = int(match.group(2))
        self.mirrors = int(match.group(3))
        self.missed = int(match.group(4))
        self.current = int(match.group(5))

        self.match_percentage = int(match.group(6))
        self.complete_percentage = int(match.group(7))

        return True

    def calculate_hit_rate(self):

        if self.wanted == 0:
            return 0.0

        total_hits = self.local + self.mirrors

        hit_rate = (
            total_hits / self.wanted
        ) * 100

        return hit_rate

    def display_report(self):

        print("===== YOCTO CACHE ANALYSIS =====")

        print(f"Requested objects : {self.wanted}")
        print(f"Local cache hits  : {self.local}")
        print(f"Mirror cache hits : {self.mirrors}")
        print(f"Cache misses      : {self.missed}")
        print(f"Current tasks     : {self.current}")

        print(f"Match percentage  : {self.match_percentage}%")

        print(
            f"Complete percentage: "
            f"{self.complete_percentage}%"
        )

        print(
            f"Cache hit rate    : "
            f"{self.calculate_hit_rate():.2f}%"
        )

    def run(self):

        if not self.read_log():
            return False

        if not self.analyze_cache():
            return False

        self.display_report()

        return True


def main():

    if len(sys.argv) != 2:
        print("Usage: python3 cache_analyzer.py <log_file>")
        return 1

    analyzer = CacheAnalyzer(sys.argv[1])

    if analyzer.run():
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
