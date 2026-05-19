from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from pathlib import Path


def _run_git(repo_path: Path, args: list[str]) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repo_path), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return completed.stdout


def _canonical_contributor(author_name: str, author_email: str, student_mapping: dict[str, str]) -> str:
    local = author_email.split("@", 1)[0].lower()
    normalized_name = author_name.strip() or author_email
    if local in student_mapping:
        return student_mapping[local]
    for username, student_name in student_mapping.items():
        if username in author_email.lower() or username == author_name.lower():
            return student_name
    return normalized_name


def _ownership_bucket(path: str) -> str:
    parts = Path(path).parts
    if not parts:
        return path
    if len(parts) == 1:
        return parts[0]
    if parts[0] in {"src", "app", "services", "server", "client", "pkg", "internal"}:
        return "/".join(parts[:2])
    return parts[0]


def analyze_git_history(repo_path: Path, student_mapping: dict[str, str] | None = None) -> dict:
    student_mapping = student_mapping or {}
    log_format = "--format=__COMMIT__%x1f%H%x1f%an%x1f%ae%x1f%aI"
    raw_log = _run_git(repo_path, ["log", log_format, "--numstat", "--find-renames"])

    contributors: dict[str, dict] = defaultdict(
        lambda: {
            "commits": 0,
            "lines_added": 0,
            "lines_deleted": 0,
            "files_changed": 0,
            "files": Counter(),
            "ownership_areas": Counter(),
            "timeline": Counter(),
            "emails": set(),
            "commit_hashes": [],
        }
    )
    total_commits = 0
    current: str | None = None

    for line in raw_log.splitlines():
        if line.startswith("__COMMIT__"):
            _, commit_hash, author_name, author_email, authored_at = line.split("\x1f")
            current = _canonical_contributor(author_name, author_email, student_mapping)
            bucket = contributors[current]
            bucket["commits"] += 1
            bucket["timeline"][authored_at[:10]] += 1
            bucket["emails"].add(author_email)
            bucket["commit_hashes"].append(commit_hash)
            total_commits += 1
            continue

        if not current or not line.strip():
            continue

        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added_raw, deleted_raw, file_path = parts[:3]
        added = int(added_raw) if added_raw.isdigit() else 0
        deleted = int(deleted_raw) if deleted_raw.isdigit() else 0
        bucket = contributors[current]
        bucket["lines_added"] += added
        bucket["lines_deleted"] += deleted
        bucket["files_changed"] += 1
        bucket["files"][file_path] += 1
        bucket["ownership_areas"][_ownership_bucket(file_path)] += 1

    serializable = {}
    for contributor, data in contributors.items():
        serializable[contributor] = {
            "commits": data["commits"],
            "lines_added": data["lines_added"],
            "lines_deleted": data["lines_deleted"],
            "files_changed": data["files_changed"],
            "emails": sorted(data["emails"]),
            "commit_hashes": data["commit_hashes"][:20],
            "top_files": data["files"].most_common(15),
            "ownership_areas": data["ownership_areas"].most_common(10),
            "timeline": dict(sorted(data["timeline"].items())),
        }

    return {
        "total_commits": total_commits,
        "contributors": serializable,
    }
