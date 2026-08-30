from __future__ import annotations

import json
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any


class GitHubError(RuntimeError):
    """Raised when the gh CLI reports an error."""


@dataclass(frozen=True)
class Repository:
    owner: str
    name: str
    url: str


class GitHub:
    def __init__(self, *, dry_run: bool = False) -> None:
        self.dry_run = dry_run

    def check_cli(self) -> None:
        if shutil.which("gh") is None:
            raise GitHubError("GitHub CLI não encontrado. Instale o comando 'gh'.")

        result = subprocess.run(
            ["gh", "auth", "status"],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()
            raise GitHubError(f"GitHub CLI não está autenticado: {message}")

    def _run(self, *args: str) -> str:
        command = ["gh", *args]
        result = subprocess.run(
            command,
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()
            raise GitHubError(f"{' '.join(command)}: {message}")
        return result.stdout.strip()

    def repository(self, full_name: str) -> Repository | None:
        result = subprocess.run(
            ["gh", "repo", "view", full_name, "--json", "nameWithOwner,url"],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip()
            if "Could not resolve to a Repository" in message or "Not Found" in message:
                return None
            raise GitHubError(f"gh repo view {full_name}: {message}")
        data: dict[str, Any] = json.loads(result.stdout)
        owner, name = str(data["nameWithOwner"]).split("/", 1)
        return Repository(owner=owner, name=name, url=str(data["url"]))

    def user_exists(self, github_id: str) -> bool:
        result = subprocess.run(
            ["gh", "api", f"users/{github_id}", "--silent"],
            text=True,
            capture_output=True,
            check=False,
        )
        return result.returncode == 0

    def template_exists(self, template: str) -> bool:
        return self.repository(template) is not None

    def organization_exists(self, organization: str) -> bool:
        result = subprocess.run(
            ["gh", "api", f"orgs/{organization}", "--silent"],
            text=True,
            capture_output=True,
            check=False,
        )
        return result.returncode == 0

    def create_from_template(
        self,
        *,
        template: str,
        destination: str,
        private: bool = True,
    ) -> Repository:
        if self.dry_run:
            owner, name = destination.split("/", 1)
            return Repository(owner=owner, name=name, url=f"https://github.com/{destination}")

        output = self._run(
            "repo",
            "create",
            destination,
            "--private" if private else "--public",
            "--template",
            template,
        )
        # gh repo create normally prints the URL. Querying the repo afterward
        # gives us a consistent representation regardless of CLI output.
        repository = self.repository(destination)
        if repository is None:
            raise GitHubError(f"Repository was created but cannot be queried: {destination}\n{output}")
        return repository

    def add_outside_collaborator(self, *, repository: str, github_id: str) -> None:
        if self.dry_run:
            return
        self._run(
            "api",
            f"repos/{repository}/collaborators/{github_id}",
            "-X",
            "PUT",
            "-f",
            "permission=push",
        )
