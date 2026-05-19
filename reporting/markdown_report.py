from __future__ import annotations


def _bullets(items: list[str]) -> str:
    if not items:
        return "- None detected\n"
    return "".join(f"- {item}\n" for item in items)


def render_markdown_report(evidence: dict) -> str:
    structure = evidence["repo_structure"]
    ds = evidence["distributed_systems_analysis"]
    ai = evidence["ai_code_risk"]
    git = evidence["git_analysis"]
    scores = evidence["scores"]

    lines = [
        f"# Repository Grading Report: {evidence['repo_url']}",
        "",
        "## Executive Summary",
        f"- Total commits analyzed: {git.get('total_commits', 0)}",
        f"- Contributors analyzed: {len(git.get('contributors', {}))}",
        f"- Distributed-systems alignment: {ds.get('alignment')}",
        f"- AI-generated-code risk: {ai.get('risk')} ({ai.get('caveat')})",
        "",
        "## Per-Student Scores",
    ]

    for student, score in scores.get("students", {}).items():
        lines.extend(
            [
                f"### {student}",
                f"- Total: **{score['total_out_of_30']} / 30**",
                f"- Project novelty and distributed-systems relevance: {score['project_novelty_and_ds_relevance_out_of_6']} / 6",
                f"- Individual contribution: {score['individual_contribution_out_of_10']} / 10",
                f"- Code quality, documentation, AI usage, enterprise readiness, and DS alignment: {score['quality_docs_ai_enterprise_ds_alignment_out_of_14']} / 14",
                "- Evidence:",
            ]
        )
        for category, items in score["evidence"].items():
            lines.append(f"  - {category.title()}: " + " ".join(items))
        lines.append("")

    lines.extend(
        [
            "## Git Contribution Evidence",
        ]
    )
    for contributor, data in git.get("contributors", {}).items():
        areas = ", ".join(f"{area} ({count})" for area, count in data.get("ownership_areas", [])[:8]) or "None"
        lines.extend(
            [
                f"### {contributor}",
                f"- Commits: {data.get('commits', 0)}",
                f"- Lines added/deleted: +{data.get('lines_added', 0)} / -{data.get('lines_deleted', 0)}",
                f"- Files changed: {data.get('files_changed', 0)}",
                f"- Main ownership areas: {areas}",
                f"- Timeline: {data.get('timeline', {})}",
                "",
            ]
        )

    lines.extend(
        [
            "## Repository Structure",
            f"- File count: {structure.get('file_count', 0)}",
            f"- README present: {structure.get('readme_present')}",
            f"- Documentation files: {len(structure.get('documentation_files', []))}",
            f"- Test files: {len(structure.get('test_files', []))}",
            f"- Docker files: {', '.join(structure.get('docker_files', [])) or 'None detected'}",
            f"- Kubernetes files: {', '.join(structure.get('kubernetes_files', [])) or 'None detected'}",
            f"- CI/CD files: {', '.join(structure.get('ci_cd_files', [])) or 'None detected'}",
            f"- API definition files: {', '.join(structure.get('api_definition_files', [])) or 'None detected'}",
            "",
            "## Distributed Systems Evidence",
        ]
    )
    for category, present in ds.get("present", {}).items():
        files = [item["file"] for item in ds.get("evidence", {}).get(category, [])[:10]]
        lines.append(f"- {category}: {'present' if present else 'not detected'}; evidence files: {', '.join(files) or 'None'}")

    lines.extend(
        [
            "",
            "## AI-Code-Risk Heuristic",
            f"- Risk label: {ai.get('risk')}",
            f"- Heuristic points: {ai.get('heuristic_points')}",
            "- Reasons:",
            _bullets(ai.get("reasons", [])).rstrip(),
            "",
            "## Caveats",
        ]
    )
    lines.extend(f"- {caveat}" for caveat in evidence.get("caveats", []))
    lines.append("")
    return "\n".join(lines)
