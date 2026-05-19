# GitHub Repository Grader

Python 3.11 tool for grading graduate distributed systems final-project repositories. It clones a GitHub repository, analyzes commit history and repository evidence, applies a 30-point rubric, and emits both a Markdown report and a JSON evidence file.

## What It Measures

- Git commits, lines added, lines deleted, files changed, and timeline per contributor.
- Main ownership areas by files and directories touched.
- Repository structure, README, docs, tests, Docker/Kubernetes files, CI/CD files, and API definitions.
- Distributed-systems signals such as message queues, event-driven components, microservices, databases, observability, retry logic, and resilience patterns.
- AI-generated-code risk as `Low`, `Medium`, `High`, or `Very High` using heuristic signals only.

The AI-risk label is not an exact AI percentage and is not proof of misconduct.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Git must be installed and available on `PATH`.

If your environment blocks build-isolation downloads, install from an activated Python 3.11 virtual environment with:

```bash
pip install -e ".[dev]" --no-build-isolation
```

## Usage

```bash
python grade_repo.py https://github.com/org/repo
```

With a GitHub token and student mapping:

```bash
python grade_repo.py https://github.com/org/repo \
  --github-token "$GITHUB_TOKEN" \
  --students-csv students.csv \
  --output-dir reports
```

The student CSV must contain:

```csv
student_name,github_username
Ada Lovelace,adalovelace
Grace Hopper,ghopper
```

Outputs:

- `reports/<owner>-<repo>-report.md`
- `reports/<owner>-<repo>-evidence.json`

## Rubric

Each student receives a score out of 30:

- Project novelty and distributed systems relevance: 6 points, same for all team members.
- Individual contribution: 10 points, based on commits, churn, files changed, and ownership breadth.
- Code quality, documentation, AI usage, enterprise readiness, and distributed systems alignment: 14 points.

The generated report includes evidence for each category and caveats for pair programming, squashed commits, non-code contributions, generated files, and rebased history.

## Development

Run tests:

```bash
pytest
```

Project layout:

```text
collectors/github_collector.py
analyzers/git_analyzer.py
analyzers/repo_structure_analyzer.py
analyzers/distributed_systems_analyzer.py
analyzers/ai_code_risk_analyzer.py
scoring/rubric.py
reporting/markdown_report.py
grade_repo.py
```
