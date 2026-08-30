from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Student:
    name: str
    github_id: str


def read_students(path: Path, *, skip_invalid: bool = False) -> list[Student]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        fields = {field.strip() for field in (reader.fieldnames or []) if field}
        required = {"nome", "github_id"}
        missing = required - fields
        if missing:
            raise ValueError(
                f"CSV sem as colunas obrigatórias: {', '.join(sorted(missing))}"
            )

        students: list[Student] = []
        seen: set[str] = set()
        invalid_rows: list[str] = []
        for line_number, row in enumerate(reader, start=2):
            name = (row.get("nome") or "").strip()
            github_id = (row.get("github_id") or "").strip()
            if not name or not github_id:
                invalid_rows.append(
                    f"Linha {line_number}: nome e github_id são obrigatórios"
                )
                continue
            if github_id in seen:
                raise ValueError(f"Linha {line_number}: github_id duplicado: {github_id}")
            seen.add(github_id)
            students.append(Student(name=name, github_id=github_id))

    if invalid_rows and not skip_invalid:
        details = "\n".join(invalid_rows)
        raise ValueError(f"CSV contém linha(s) inválida(s):\n{details}")

    if not students:
        raise ValueError("CSV não contém nenhum aluno válido")

    return students
