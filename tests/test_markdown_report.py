from reporting.markdown_report import render_markdown_report


def test_render_markdown_report_contains_scores_and_caveats():
    evidence = {
        "repo_url": "https://github.com/example/project",
        "git_analysis": {
            "total_commits": 1,
            "contributors": {
                "Ada": {
                    "commits": 1,
                    "lines_added": 10,
                    "lines_deleted": 1,
                    "files_changed": 2,
                    "ownership_areas": [("src", 2)],
                    "timeline": {"2026-05-01": 1},
                }
            },
        },
        "repo_structure": {
            "file_count": 4,
            "readme_present": True,
            "documentation_files": ["README.md"],
            "test_files": ["tests/test_app.py"],
            "docker_files": ["Dockerfile"],
            "kubernetes_files": [],
            "ci_cd_files": [".github/workflows/test.yml"],
            "api_definition_files": [],
        },
        "distributed_systems_analysis": {
            "alignment": "Moderate",
            "present": {"message_queues": True},
            "evidence": {"message_queues": [{"file": "src/queue.py"}]},
        },
        "ai_code_risk": {
            "risk": "Low",
            "caveat": "heuristic only",
            "heuristic_points": 0,
            "reasons": ["No strong heuristic AI-generation signals found."],
        },
        "scores": {
            "students": {
                "Ada": {
                    "total_out_of_30": 25,
                    "project_novelty_and_ds_relevance_out_of_6": 5,
                    "individual_contribution_out_of_10": 8,
                    "quality_docs_ai_enterprise_ds_alignment_out_of_14": 12,
                    "evidence": {
                        "project": ["Project evidence."],
                        "individual": ["Individual evidence."],
                        "quality": ["Quality evidence."],
                    },
                }
            }
        },
        "caveats": ["Git history may not capture pair programming."],
    }

    report = render_markdown_report(evidence)

    assert "# Repository Grading Report" in report
    assert "Ada" in report
    assert "Git history may not capture pair programming." in report
