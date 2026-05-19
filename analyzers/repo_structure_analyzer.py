from __future__ import annotations

from pathlib import Path


DOC_NAMES = {"readme", "architecture", "design", "docs", "adr", "runbook"}
TEST_MARKERS = {"test", "tests", "spec", "__tests__"}
CI_PATHS = {".github/workflows", ".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml", "circle.yml"}
API_PATTERNS = {".proto", ".graphql", "openapi", "swagger", "api.yaml", "api.yml"}


def _iter_files(repo_path: Path) -> list[Path]:
    ignored = {".git", "node_modules", ".venv", "venv", "dist", "build", "target", "__pycache__"}
    files: list[Path] = []
    for path in repo_path.rglob("*"):
        if any(part in ignored for part in path.parts):
            continue
        if path.is_file():
            files.append(path)
    return files


def analyze_repo_structure(repo_path: Path) -> dict:
    files = _iter_files(repo_path)
    rel_files = [path.relative_to(repo_path).as_posix() for path in files]
    suffix_counts: dict[str, int] = {}
    for file_path in files:
        suffix = file_path.suffix.lower() or "[no extension]"
        suffix_counts[suffix] = suffix_counts.get(suffix, 0) + 1

    lower_paths = [path.lower() for path in rel_files]
    docker_files = [path for path in rel_files if Path(path).name.lower() in {"dockerfile", "docker-compose.yml", "docker-compose.yaml"}]
    kubernetes_files = [
        path for path in rel_files if any(marker in path.lower() for marker in ("k8s", "kubernetes", "helm", "deployment.yaml", "service.yaml", "ingress.yaml"))
    ]
    ci_files = [path for path in rel_files if any(path.startswith(ci) or path == ci for ci in CI_PATHS)]
    docs = [path for path in rel_files if any(part in DOC_NAMES for part in path.lower().replace("-", "_").split("/")) or Path(path).suffix.lower() in {".md", ".rst"}]
    tests = [path for path in rel_files if any(marker in path.lower().split("/") for marker in TEST_MARKERS) or Path(path).name.lower().startswith("test_")]
    api_defs = [path for path in rel_files if any(pattern in path.lower() for pattern in API_PATTERNS)]

    readme_path = next((repo_path / path for path in rel_files if Path(path).name.lower().startswith("readme")), None)
    readme_text = ""
    if readme_path and readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8", errors="ignore")[:12000]

    return {
        "file_count": len(files),
        "top_level_entries": sorted(path.name for path in repo_path.iterdir() if path.name != ".git"),
        "language_file_counts": dict(sorted(suffix_counts.items(), key=lambda item: item[1], reverse=True)),
        "readme_present": bool(readme_path),
        "readme_excerpt": readme_text[:2000],
        "documentation_files": docs[:50],
        "test_files": tests[:100],
        "docker_files": docker_files,
        "kubernetes_files": kubernetes_files,
        "ci_cd_files": ci_files,
        "api_definition_files": api_defs,
        "has_docs": bool(docs),
        "has_tests": bool(tests),
        "has_docker": bool(docker_files),
        "has_kubernetes": bool(kubernetes_files),
        "has_ci_cd": bool(ci_files),
        "has_api_definitions": bool(api_defs),
        "sample_files": rel_files[:100],
    }
