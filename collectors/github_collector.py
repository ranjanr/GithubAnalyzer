from __future__ import annotations

from dataclasses import dataclass, field
from itertools import islice
from urllib.parse import urlparse


@dataclass
class GitHubMetadata:
    full_name: str | None = None
    description: str | None = None
    stars: int | None = None
    forks: int | None = None
    open_issues: int | None = None
    default_branch: str | None = None
    contributors: list[str] = field(default_factory=list)
    api_available: bool = False
    error: str | None = None


def _repo_full_name(repo_url: str) -> str | None:
    parsed = urlparse(repo_url)
    path = parsed.path.strip("/") if parsed.netloc else repo_url.split("github.com/")[-1].strip("/")
    path = path.removesuffix(".git")
    parts = [part for part in path.split("/") if part]
    if len(parts) >= 2:
        return f"{parts[-2]}/{parts[-1]}"
    return None


def collect_github_metadata(repo_url: str, github_token: str | None = None) -> GitHubMetadata:
    full_name = _repo_full_name(repo_url)
    metadata = GitHubMetadata(full_name=full_name)
    if not github_token or not full_name:
        return metadata

    try:
        from github import Github
    except ImportError as exc:
        metadata.error = f"PyGithub is not installed: {exc}"
        return metadata

    try:
        client = Github(github_token)
        repo = client.get_repo(full_name)
        metadata.description = repo.description
        metadata.stars = repo.stargazers_count
        metadata.forks = repo.forks_count
        metadata.open_issues = repo.open_issues_count
        metadata.default_branch = repo.default_branch
        metadata.contributors = [user.login for user in islice(repo.get_contributors(), 100)]
        metadata.api_available = True
    except Exception as exc:  # PyGithub raises several API-specific exception types.
        metadata.error = str(exc)
    return metadata
