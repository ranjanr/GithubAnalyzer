from scoring.rubric import score_repository


def test_score_repository_returns_student_score_with_evidence():
    git_analysis = {
        "total_commits": 3,
        "contributors": {
            "Ada": {
                "commits": 2,
                "lines_added": 100,
                "lines_deleted": 20,
                "files_changed": 5,
                "ownership_areas": [("services/api", 4)],
            },
            "Grace": {
                "commits": 1,
                "lines_added": 50,
                "lines_deleted": 5,
                "files_changed": 2,
                "ownership_areas": [("docs", 2)],
            },
        },
    }
    structure = {
        "has_docs": True,
        "readme_present": True,
        "has_tests": True,
        "has_ci_cd": True,
        "has_docker": True,
        "has_kubernetes": False,
        "has_api_definitions": True,
    }
    distributed = {
        "signal_breadth": 5,
        "present": {"distributed_patterns": True, "observability_logging": True, "retry_logic": True},
    }
    ai_risk = {"risk": "Low"}

    result = score_repository(git_analysis, structure, distributed, ai_risk)

    assert set(result["students"]) == {"Ada", "Grace"}
    assert result["students"]["Ada"]["total_out_of_30"] > result["students"]["Grace"]["total_out_of_30"]
    assert result["students"]["Ada"]["evidence"]["individual"]
