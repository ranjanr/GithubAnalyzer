from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlparse

from analyzers.ai_code_risk_analyzer import analyze_ai_code_risk
from analyzers.distributed_systems_analyzer import analyze_distributed_systems
from analyzers.git_analyzer import analyze_git_history
from analyzers.repo_structure_analyzer import analyze_repo_structure
from collectors.github_collector import collect_github_metadata
from reporting.markdown_report import render_markdown_report
from scoring.rubric import score_repository


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Grade a GitHub repository for a graduate distributed systems final project."
    )
    parser.add_argument("repo_url", help="GitHub repository URL, for example https://github.com/org/repo")
    parser.add_argument("--github-token", help="Optional GitHub token for API metadata collection")
    parser.add_argument("--students-csv", type=Path, help="Optional CSV mapping student names to GitHub usernames")
    parser.add_argument("--work-dir", type=Path, default=Path("work"), help="Directory used for local clones")
    parser.add_argument("--output-dir", type=Path, default=Path("reports"), help="Directory for report outputs")
    parser.add_argument("--keep-clone", action="store_true", help="Keep an existing clone instead of deleting it first")
    return parser.parse_args()


def load_student_mapping(csv_path: Path | None) -> dict[str, str]:
    if not csv_path:
        return {}

    mapping: dict[str, str] = {}
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"student_name", "github_username"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError("Student CSV must include student_name and github_username columns.")
        for row in reader:
            name = (row.get("student_name") or "").strip()
            username = (row.get("github_username") or "").strip().lower()
            if name and username:
                mapping[username] = name
    return mapping


def repository_slug(repo_url: str) -> str:
    parsed = urlparse(repo_url)
    if parsed.netloc:
        path = parsed.path.strip("/")
    else:
        path = repo_url.rstrip("/").split("github.com/")[-1]
    path = path.removesuffix(".git")
    parts = [part for part in path.split("/") if part]
    if len(parts) >= 2:
        return f"{parts[-2]}-{parts[-1]}"
    return parts[-1] if parts else "repository"


def clone_repository(repo_url: str, destination: Path, keep_clone: bool = False) -> None:
    if destination.exists() and not keep_clone:
        shutil.rmtree(destination)
    if destination.exists():
        subprocess.run(["git", "-C", str(destination), "fetch", "--all", "--prune"], check=True)
        return

    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", repo_url, str(destination)], check=True)


def build_evidence(
    repo_url: str,
    local_repo: Path,
    student_mapping: dict[str, str],
    github_token: str | None,
) -> dict:
    git_analysis = analyze_git_history(local_repo, student_mapping)
    structure = analyze_repo_structure(local_repo)
    distributed_systems = analyze_distributed_systems(local_repo)
    ai_risk = analyze_ai_code_risk(local_repo, git_analysis)
    github_metadata = collect_github_metadata(repo_url, github_token)
    scores = score_repository(git_analysis, structure, distributed_systems, ai_risk)

    return {
        "repo_url": repo_url,
        "local_repo": str(local_repo),
        "github_metadata": asdict(github_metadata),
        "git_analysis": git_analysis,
        "repo_structure": structure,
        "distributed_systems_analysis": distributed_systems,
        "ai_code_risk": ai_risk,
        "scores": scores,
        "caveats": [
            "Git history may undercount pair programming, design work, debugging sessions, reviews, and oral contributions.",
            "Large squashed commits, generated files, copied starter code, or rebased history can distort individual contribution metrics.",
            "AI-code-risk labels are heuristic indicators only and are not exact percentages or proof of misconduct.",
        ],
    }


def main() -> None:
    args = parse_args()
    student_mapping = load_student_mapping(args.students_csv)
    slug = repository_slug(args.repo_url)
    local_repo = args.work_dir / slug
    args.output_dir.mkdir(parents=True, exist_ok=True)

    clone_repository(args.repo_url, local_repo, keep_clone=args.keep_clone)
    evidence = build_evidence(args.repo_url, local_repo, student_mapping, args.github_token)

    evidence_path = args.output_dir / f"{slug}-evidence.json"
    report_path = args.output_dir / f"{slug}-report.md"

    evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
    report_path.write_text(render_markdown_report(evidence), encoding="utf-8")

    print(f"Markdown report: {report_path}")
    print(f"JSON evidence: {evidence_path}")


if __name__ == "__main__":
    main()
