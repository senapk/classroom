from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .github import GitHub, GitHubError
from .students import read_students

_VALID_NAME = re.compile(r"^[A-Za-z0-9._-]+$")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Cria repositórios privados de atividades a partir de um template GitHub."
    )
    parser.add_argument("--organization", required=True, help="Organização do GitHub")
    parser.add_argument("--activity", required=True, help="Nome da atividade")
    parser.add_argument("--template", required=True, help="Template: org/repo ou URL do GitHub")
    parser.add_argument("--students", required=True, type=Path, help="CSV com nome,github_id")
    parser.add_argument("--dry-run", action="store_true", help="Não altera o GitHub")
    parser.add_argument(
        "--skip-invalid",
        action="store_true",
        help="Ignora linhas inválidas do CSV em vez de interromper a execução",
    )
    parser.add_argument("--yes", action="store_true", help="Não pede confirmação")
    return parser


def normalize_template(value: str) -> str:
    value = value.strip().rstrip("/")
    value = re.sub(r"^https?://github\.com/", "", value)
    value = value.removesuffix(".git")
    if value.count("/") != 1:
        raise ValueError("Template deve ser org/repo ou uma URL de repositório GitHub")
    return value


def validate_name(value: str, label: str) -> None:
    if not _VALID_NAME.fullmatch(value):
        raise ValueError(f"{label} contém caracteres inválidos: {value!r}")


def main() -> int:
    args = build_parser().parse_args()

    try:
        validate_name(args.organization, "organization")
        validate_name(args.activity, "activity")
        template = normalize_template(args.template)
        students = read_students(args.students, skip_invalid=args.skip_invalid)
    except (OSError, ValueError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 2

    github = GitHub(dry_run=args.dry_run)

    try:
        github.check_cli()
        if not github.organization_exists(args.organization):
            raise GitHubError(f"Organização não encontrada ou sem acesso: {args.organization}")
        if not github.template_exists(template):
            raise GitHubError(f"Template não encontrado ou sem acesso: {template}")

        for student in students:
            if not github.user_exists(student.github_id):
                raise GitHubError(f"GitHub ID não encontrado: {student.github_id}")
    except GitHubError as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 1

    print(f"Atividade:    {args.activity}")
    print(f"Organização:  {args.organization}")
    print(f"Template:     {template}")
    print(f"Alunos:       {len(students)}")
    if args.dry_run:
        print("Modo:         DRY RUN")
    print()

    planned: list[tuple[str, str, str]] = []
    for student in students:
        repository = f"{args.organization}/{args.activity}-{student.github_id}"
        existing = github.repository(repository)
        if existing:
            print(f"✓ {student.name} ({student.github_id}) → {repository} — já existe")
            if not args.dry_run:
                try:
                    github.add_outside_collaborator(
                        repository=repository,
                        github_id=student.github_id,
                    )
                except GitHubError as error:
                    print(f"✗ {repository} — não foi possível garantir o acesso: {error}", file=sys.stderr)
                    return 1
        else:
            print(f"+ {student.name} ({student.github_id}) → {repository} — será criado")
            planned.append((student.name, student.github_id, repository))

    if not planned:
        print("\nNenhum repositório novo.")
        return 0

    if args.dry_run:
        print(f"\nDRY RUN: {len(planned)} repositório(s) seriam criados.")
        return 0

    if not args.yes:
        answer = input(f"\nCriar {len(planned)} repositório(s) e adicionar os alunos? [y/N] ")
        if answer.strip().lower() not in {"y", "yes", "s", "sim"}:
            print("Cancelado.")
            return 0

    print()
    failures = 0
    for name, github_id, repository in planned:
        try:
            github.create_from_template(template=template, destination=repository, private=True)
            github.add_outside_collaborator(repository=repository, github_id=github_id)
            print(f"✓ {name} ({github_id}) → {repository} — criado e acesso concedido")
        except GitHubError as error:
            failures += 1
            print(f"✗ {name} ({github_id}) → {repository} — {error}", file=sys.stderr)

    if failures:
        print(f"\nConcluído com {failures} erro(s).", file=sys.stderr)
        return 1

    print(f"\nConcluído: {len(planned)} repositório(s) criado(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
