from classroom.cli import normalize_template, validate_name


def test_normalize_template() -> None:
    assert normalize_template("UFCQ-POO/atividade-01") == "UFCQ-POO/atividade-01"
    assert normalize_template("https://github.com/UFCQ-POO/atividade-01/") == "UFCQ-POO/atividade-01"


def test_validate_name() -> None:
    validate_name("atividade-01", "activity")
