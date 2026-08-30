from pathlib import Path

import pytest

from classroom.students import read_students


def write_csv(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def test_read_students(tmp_path: Path) -> None:
    csv_path = write_csv(
        tmp_path / "students.csv",
        "nome,github_id\nJoão Silva,joaosilva\nMaria Souza,mariasouza\n",
    )

    students = read_students(csv_path)

    assert [student.github_id for student in students] == ["joaosilva", "mariasouza"]


def test_read_students_rejects_missing_columns(tmp_path: Path) -> None:
    csv_path = write_csv(tmp_path / "students.csv", "nome\nJoão Silva\n")

    with pytest.raises(ValueError, match="github_id"):
        read_students(csv_path)


def test_read_students_rejects_invalid_rows_by_default(tmp_path: Path) -> None:
    csv_path = write_csv(
        tmp_path / "students.csv",
        "nome,github_id\nJoão Silva,\nMaria Souza,mariasouza\n",
    )

    with pytest.raises(ValueError, match="linha\\(s\\) inválida\\(s\\)"):
        read_students(csv_path)


def test_read_students_can_skip_invalid_rows(tmp_path: Path) -> None:
    csv_path = write_csv(
        tmp_path / "students.csv",
        "nome,github_id\nJoão Silva,\nMaria Souza,mariasouza\n",
    )

    students = read_students(csv_path, skip_invalid=True)

    assert [student.github_id for student in students] == ["mariasouza"]


def test_read_students_rejects_duplicates(tmp_path: Path) -> None:
    csv_path = write_csv(
        tmp_path / "students.csv",
        "nome,github_id\nJoão Silva,joaosilva\nJoão S.,joaosilva\n",
    )

    with pytest.raises(ValueError, match="duplicado"):
        read_students(csv_path)
