from automation.report_validator import ReportValidator


def create_sample_reports(tmp_path):

    validator = ReportValidator(tmp_path)

    for filename in validator.required_files:

        file_path = tmp_path / filename

        file_path.write_text("Sample report data")

    return validator


def test_valid_directory(tmp_path):

    validator = ReportValidator(tmp_path)

    assert validator.validate_directory() is True


def test_invalid_directory(tmp_path):

    validator = ReportValidator(
        tmp_path / "missing_directory"
    )

    assert validator.validate_directory() is False


def test_all_reports_available(tmp_path):

    validator = create_sample_reports(tmp_path)

    assert validator.validate_files() is True


def test_missing_report(tmp_path):

    validator = create_sample_reports(tmp_path)

    (tmp_path / "local.conf").unlink()

    assert validator.validate_files() is False


def test_empty_report(tmp_path):

    validator = create_sample_reports(tmp_path)

    (tmp_path / "local.conf").write_text("")

    assert validator.validate_files() is False


def test_complete_validation(tmp_path):

    validator = create_sample_reports(tmp_path)

    assert validator.run() is True


def test_failed_validation(tmp_path):

    validator = ReportValidator(
        tmp_path / "missing_directory"
    )

    assert validator.run() is False
