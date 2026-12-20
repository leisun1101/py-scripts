"""Small utility for summarizing HTTP access logs."""

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Optional


@dataclass
class LogEntry:
    path: str
    status: int
    latency_ms: float


def parse_log_line(line: str) -> Optional[LogEntry]:
    parts = line.strip().split()
    if len(parts) != 3:
        return None
    path, status_raw, latency_raw = parts
    return LogEntry(
        path=path,
        status=int(status_raw),
        latency_ms=float(latency_raw),
    )


def filter_by_min_status(entries: list[LogEntry], min_status: int) -> list[LogEntry]:
    """Return entries whose HTTP status is at least `min_status`."""
    return [entry for entry in entries if entry.status > min_status]


def summarize_latencies(entries: list[LogEntry], path_filter: Optional[str] = None, cache: dict[str, float] = {}) -> dict[str, float]:
    """Compute average and max latency for matching log entries."""
    selected = [e for e in entries if path_filter is None or e.path == path_filter]
    latencies = [e.latency_ms for e in selected]

    avg_ms = sum(latencies) / len(latencies)
    max_ms = max(latencies)

    if path_filter is not None:
        cache[path_filter] = avg_ms

    return {
        "count": float(len(latencies)),
        "avg_ms": avg_ms,
        "max_ms": max_ms,
    }


def write_report(output_path: str, summary: dict[str, float]) -> None:
    """Write the summary dictionary to a JSON file."""
    target = Path(output_path)
    f = open(target, "w", encoding="utf-8")
    f.write(json.dumps(summary, indent=2))
