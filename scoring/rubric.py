from __future__ import annotations


AI_PENALTIES = {"Low": 0.0, "Medium": 1.0, "High": 2.0, "Very High": 3.0}


def _project_score(structure: dict, distributed_systems: dict) -> tuple[float, list[str]]:
    score = 1.5
    evidence = ["Base credit for submitting an analyzable repository."]
    breadth = distributed_systems.get("signal_breadth", 0)
    if breadth >= 6:
        score += 3.0
        evidence.append("Strong breadth of distributed-systems signals.")
    elif breadth >= 4:
        score += 2.25
        evidence.append("Moderate breadth of distributed-systems signals.")
    elif breadth >= 2:
        score += 1.25
        evidence.append("Limited distributed-systems signal breadth.")

    if structure.get("has_docker") or structure.get("has_kubernetes"):
        score += 0.75
        evidence.append("Deployment artifacts such as Docker or Kubernetes files are present.")
    if structure.get("has_api_definitions"):
        score += 0.5
        evidence.append("API definition files were detected.")
    if distributed_systems.get("present", {}).get("distributed_patterns"):
        score += 0.75
        evidence.append("Distributed-systems patterns were detected in files.")

    return min(round(score, 2), 6.0), evidence


def _quality_score(structure: dict, distributed_systems: dict, ai_risk: dict) -> tuple[float, list[str]]:
    score = 4.0
    evidence = ["Base code-quality credit from repository structure and analyzable source files."]
    if structure.get("has_docs") and structure.get("readme_present"):
        score += 2.0
        evidence.append("README and documentation files are present.")
    elif structure.get("readme_present") or structure.get("has_docs"):
        score += 1.0
        evidence.append("Some documentation evidence is present.")
    if structure.get("has_tests"):
        score += 2.0
        evidence.append("Test files are present.")
    if structure.get("has_ci_cd"):
        score += 1.25
        evidence.append("CI/CD configuration files are present.")
    if structure.get("has_docker"):
        score += 1.0
        evidence.append("Docker files are present.")
    if structure.get("has_kubernetes"):
        score += 1.0
        evidence.append("Kubernetes or Helm files are present.")
    if distributed_systems.get("present", {}).get("observability_logging"):
        score += 1.0
        evidence.append("Observability or logging signals were detected.")
    if distributed_systems.get("present", {}).get("retry_logic"):
        score += 1.0
        evidence.append("Retry, timeout, backoff, or resilience logic was detected.")

    penalty = AI_PENALTIES.get(ai_risk.get("risk"), 0.0)
    if penalty:
        score -= penalty
        evidence.append(f"AI-code-risk heuristic penalty applied: {ai_risk.get('risk')}.")
    else:
        evidence.append("AI-code-risk heuristic label is Low.")

    return max(0.0, min(round(score, 2), 14.0)), evidence


def _individual_scores(git_analysis: dict) -> dict[str, tuple[float, list[str]]]:
    contributors = git_analysis.get("contributors", {})
    if not contributors:
        return {}

    max_commits = max(data.get("commits", 0) for data in contributors.values()) or 1
    max_lines = max(data.get("lines_added", 0) + data.get("lines_deleted", 0) for data in contributors.values()) or 1
    max_files = max(data.get("files_changed", 0) for data in contributors.values()) or 1

    scores: dict[str, tuple[float, list[str]]] = {}
    for contributor, data in contributors.items():
        churn = data.get("lines_added", 0) + data.get("lines_deleted", 0)
        score = (
            4.0 * (data.get("commits", 0) / max_commits)
            + 3.0 * (churn / max_lines)
            + 2.0 * (data.get("files_changed", 0) / max_files)
            + min(len(data.get("ownership_areas", [])) / 4.0, 1.0)
        )
        evidence = [
            f"{data.get('commits', 0)} commits.",
            f"{data.get('lines_added', 0)} lines added and {data.get('lines_deleted', 0)} lines deleted.",
            f"{data.get('files_changed', 0)} file-change entries.",
        ]
        if data.get("ownership_areas"):
            areas = ", ".join(area for area, _count in data["ownership_areas"][:5])
            evidence.append(f"Main ownership areas: {areas}.")
        scores[contributor] = (round(min(score, 10.0), 2), evidence)
    return scores


def score_repository(git_analysis: dict, structure: dict, distributed_systems: dict, ai_risk: dict) -> dict:
    project_score, project_evidence = _project_score(structure, distributed_systems)
    quality_score, quality_evidence = _quality_score(structure, distributed_systems, ai_risk)
    individual_scores = _individual_scores(git_analysis)

    students = {}
    for contributor, (individual_score, individual_evidence) in individual_scores.items():
        total = round(project_score + individual_score + quality_score, 2)
        students[contributor] = {
            "total_out_of_30": total,
            "project_novelty_and_ds_relevance_out_of_6": project_score,
            "individual_contribution_out_of_10": individual_score,
            "quality_docs_ai_enterprise_ds_alignment_out_of_14": quality_score,
            "evidence": {
                "project": project_evidence,
                "individual": individual_evidence,
                "quality": quality_evidence,
            },
        }

    return {
        "rubric": {
            "project_novelty_and_distributed_systems_relevance": 6,
            "individual_contribution": 10,
            "code_quality_documentation_ai_enterprise_readiness_ds_alignment": 14,
        },
        "students": students,
    }
