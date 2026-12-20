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
    try:
        status = int(status_raw)
        latency_ms = float(latency_raw)
    except ValueError:
        return None
    return LogEntry(
        path=path,
        status=status,
        latency_ms=latency_ms,
    )


def filter_by_min_status(entries: list[LogEntry], min_status: int) -> list[LogEntry]:
    """Return entries whose HTTP status is at least `min_status`."""
    return [entry for entry in entries if entry.status >= min_status]


def summarize_latencies(
    entries: list[LogEntry],
    path_filter: Optional[str] = None,
    cache: Optional[dict[str, float]] = None,
) -> dict[str, float]:
    """Compute average and max latency for matching log entries."""
    if cache is None:
        cache = {}
    selected = [e for e in entries if path_filter is None or e.path == path_filter]
    latencies = [e.latency_ms for e in selected]

    if not latencies:
        return {
            "count": 0.0,
            "avg_ms": 0.0,
            "max_ms": 0.0,
        }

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
    target.write_text(json.dumps(summary, indent=2), encoding="utf-8")
