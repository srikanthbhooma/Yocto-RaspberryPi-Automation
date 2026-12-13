from automation.build_analyzer import BuildAnalyzer


def create_sample_log(tmp_path):

    log_file = tmp_path / "build-summary.txt"

    log_file.write_text(
        "WARNING: Source fetch warning 1\n"
        "WARNING: Source fetch warning 2\n"
        "WARNING: Source fetch warning 3\n"
        "NOTE: Tasks Summary: Attempted 5685 tasks "
        "of which 0 didn't need to be rerun "
        "and all succeeded.\n"
        "Summary: There were 3 WARNING messages.\n"
    )

    return log_file


def test_read_valid_log(tmp_path):

    log_file = create_sample_log(tmp_path)

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.read_log() is True


def test_missing_log(tmp_path):

    analyzer = BuildAnalyzer(
        tmp_path / "missing_log.txt"
    )

    assert analyzer.read_log() is False


def test_total_tasks(tmp_path):

    analyzer = BuildAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.read_log() is True
    assert analyzer.analyze_tasks() is True
    assert analyzer.total_tasks == 5685


def test_reused_tasks(tmp_path):

    log_file = tmp_path / "reused_log.txt"

    log_file.write_text(
        "NOTE: Tasks Summary: Attempted 5685 tasks "
        "of which 2000 didn't need to be rerun "
        "and all succeeded.\n"
    )

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_tasks() is True
    assert analyzer.reused_tasks == 2000


def test_warning_count(tmp_path):

    analyzer = BuildAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.read_log() is True

    analyzer.analyze_messages()

    assert analyzer.warnings == 3


def test_error_count(tmp_path):

    log_file = tmp_path / "error_log.txt"

    log_file.write_text(
        "ERROR: Compilation failed\n"
        "ERROR: Task execution failed\n"
    )

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.read_log() is True

    analyzer.analyze_messages()

    assert analyzer.errors == 2


def test_successful_build(tmp_path):

    analyzer = BuildAnalyzer(
        create_sample_log(tmp_path)
    )

    assert analyzer.run() is True
    assert analyzer.build_success is True


def test_failed_build(tmp_path):

    log_file = tmp_path / "failed_build.txt"

    log_file.write_text(
        "ERROR: Compilation failed\n"
        "NOTE: Tasks Summary: Attempted 100 tasks "
        "of which 0 didn't need to be rerun "
        "and 1 failed.\n"
    )

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.run() is False
    assert analyzer.build_success is False


def test_missing_task_summary(tmp_path):

    log_file = tmp_path / "invalid_log.txt"

    log_file.write_text("Invalid build log data")

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.read_log() is True
    assert analyzer.analyze_tasks() is False


def test_empty_log(tmp_path):

    log_file = tmp_path / "empty_log.txt"

    log_file.write_text("")

    analyzer = BuildAnalyzer(log_file)

    assert analyzer.run() is False
