from __future__ import annotations

from pathlib import Path

from analyzers.repo_structure_analyzer import _iter_files


SIGNALS = {
    "message_queues": ["kafka", "rabbitmq", "sqs", "pubsub", "nats", "redis stream", "celery", "queue"],
    "event_driven": ["event", "subscriber", "consumer", "producer", "webhook", "stream", "topic"],
    "microservices": ["microservice", "service discovery", "gateway", "grpc", "protobuf", "sidecar"],
    "database_usage": ["postgres", "mysql", "mongodb", "dynamodb", "redis", "sqlite", "sequelize", "prisma", "sqlalchemy"],
    "observability_logging": ["logger", "logging", "opentelemetry", "prometheus", "grafana", "metrics", "trace", "span"],
    "retry_logic": ["retry", "backoff", "timeout", "circuit breaker", "idempotent"],
    "distributed_patterns": [
        "leader election",
        "consensus",
        "replication",
        "sharding",
        "partition",
        "eventual consistency",
        "saga",
        "outbox",
        "load balancer",
        "rate limit",
        "cache",
    ],
}


def _read_candidate_text(path: Path) -> str:
    if path.stat().st_size > 500_000:
        return ""
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".jar", ".class"}:
        return ""
    return path.read_text(encoding="utf-8", errors="ignore").lower()


def analyze_distributed_systems(repo_path: Path) -> dict:
    files = _iter_files(repo_path)
    evidence: dict[str, list[dict[str, str]]] = {key: [] for key in SIGNALS}

    for path in files:
        text = _read_candidate_text(path)
        if not text:
            continue
        rel_path = path.relative_to(repo_path).as_posix()
        for category, terms in SIGNALS.items():
            matches = [term for term in terms if term in text or term in rel_path.lower()]
            if matches:
                evidence[category].append({"file": rel_path, "signals": sorted(set(matches))[:8]})

    capped = {key: value[:25] for key, value in evidence.items()}
    signal_counts = {key: len(value) for key, value in capped.items()}
    present = {key: bool(value) for key, value in capped.items()}
    breadth = sum(1 for value in present.values() if value)

    if breadth >= 6:
        alignment = "Strong"
    elif breadth >= 4:
        alignment = "Moderate"
    elif breadth >= 2:
        alignment = "Limited"
    else:
        alignment = "Weak"

    return {
        "alignment": alignment,
        "signal_breadth": breadth,
        "present": present,
        "signal_counts": signal_counts,
        "evidence": capped,
    }
