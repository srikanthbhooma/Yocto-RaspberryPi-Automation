from automation.cache_analyzer import CacheAnalyzer


def create_sample_log(tmp_path):

    log_file = tmp_path / "build-summary.txt"

    log_file.write_text(
        "Sstate summary: Wanted 2629 Local 0 "
        "Mirrors 0 Missed 2629 Current 0 "
        "(0% match, 0% complete)\n"
    )

    return log_file


def test_read_valid_log(tmp_path):

    analyzer = CacheAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.read_log() is True


def test_missing_log(tmp_path):

    analyzer = CacheAnalyzer(
        tmp_path / "missing_log.txt"
    )

    assert analyzer.read_log() is False


def test_cache_statistics(tmp_path):

    analyzer = CacheAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is True

    assert analyzer.wanted == 2629
    assert analyzer.local == 0
    assert analyzer.mirrors == 0
    assert analyzer.missed == 2629
    assert analyzer.current == 0


def test_zero_cache_hits(tmp_path):

    analyzer = CacheAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is True

    assert analyzer.calculate_hit_rate() == 0.0


def test_partial_cache_hits(tmp_path):

    log_file = tmp_path / "partial_cache.txt"

    log_file.write_text(
        "Sstate summary: Wanted 1000 Local 200 "
        "Mirrors 300 Missed 500 Current 0 "
        "(50% match, 50% complete)\n"
    )

    analyzer = CacheAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is True

    assert analyzer.calculate_hit_rate() == 50.0


def test_full_cache_hits(tmp_path):

    log_file = tmp_path / "full_cache.txt"

    log_file.write_text(
        "Sstate summary: Wanted 1000 Local 400 "
        "Mirrors 600 Missed 0 Current 0 "
        "(100% match, 100% complete)\n"
    )

    analyzer = CacheAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is True

    assert analyzer.calculate_hit_rate() == 100.0


def test_zero_requested_objects(tmp_path):

    log_file = tmp_path / "zero_cache.txt"

    log_file.write_text(
        "Sstate summary: Wanted 0 Local 0 "
        "Mirrors 0 Missed 0 Current 1000 "
        "(0% match, 100% complete)\n"
    )

    analyzer = CacheAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is True

    assert analyzer.calculate_hit_rate() == 0.0


def test_invalid_cache_summary(tmp_path):

    log_file = tmp_path / "invalid_cache.txt"

    log_file.write_text("Invalid cache information")

    analyzer = CacheAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_cache() is False


def test_empty_log(tmp_path):

    log_file = tmp_path / "empty_log.txt"

    log_file.write_text("")

    analyzer = CacheAnalyzer(log_file)

    assert analyzer.run() is False


def test_complete_cache_analysis(tmp_path):

    analyzer = CacheAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.run() is True

    assert analyzer.match_percentage == 0
    assert analyzer.complete_percentage == 0
