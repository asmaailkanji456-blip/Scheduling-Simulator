"""OS1 CPU Scheduling Simulator - Group FZGN.

Algorithms: FCFS and SRTF. Reads input.txt from the current directory.
No third-party Python packages are required.
"""

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Process:
    name: str
    arrival: int
    burst: int
    priority: int


def pid_number(name):
    """Use the numeric process ID to break exact ties (P2 before P5)."""
    match = re.fullmatch(r"P(\d+)", name, re.IGNORECASE)
    return (0, int(match.group(1))) if match else (1, name)


def load_processes(filename="input.txt"):
    processes = []
    for line_no, raw in enumerate(Path(filename).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line or line.lower().startswith("q "):
            continue  # q is used only for Round Robin, not for FCFS/SRTF.
        fields = line.split()
        if len(fields) != 4:
            raise ValueError(f"Line {line_no}: expected name arrival burst priority")
        name = fields[0].upper()
        arrival, burst, priority = map(int, fields[1:])
        if arrival < 0 or burst <= 0:
            raise ValueError(f"Line {line_no}: arrival must be >= 0, burst must be > 0")
        processes.append(Process(name, arrival, burst, priority))
    if not processes or len({p.name for p in processes}) != len(processes):
        raise ValueError("Input must have processes with distinct names")
    return processes


def add_segment(segments, name, start, end):
    if start == end:
        return
    if segments and segments[-1][0] == name and segments[-1][2] == start:
        segments[-1] = (name, segments[-1][1], end)
    else:
        segments.append((name, start, end))


def fcfs(processes):
    """Non-preemptive First Come First Served."""
    segments, first, finish = [], {}, {}
    time = 0
    for p in sorted(processes, key=lambda p: (p.arrival, pid_number(p.name))):
        if time < p.arrival:
            add_segment(segments, "IDLE", time, p.arrival)
            time = p.arrival
        first[p.name] = time
        add_segment(segments, p.name, time, time + p.burst)
        time += p.burst
        finish[p.name] = time
    return calculate(processes, segments, first, finish)


def srtf(processes):
    """Preemptive shortest remaining time; decision refreshed every time unit."""
    remaining = {p.name: p.burst for p in processes}
    first, finish, segments = {}, {}, []
    time = 0
    while len(finish) < len(processes):
        ready = [p for p in processes if p.arrival <= time and remaining[p.name] > 0]
        if not ready:
            next_time = min(p.arrival for p in processes if remaining[p.name] > 0)
            add_segment(segments, "IDLE", time, next_time)
            time = next_time
            continue
        p = min(ready, key=lambda p: (remaining[p.name], p.arrival, pid_number(p.name)))
        first.setdefault(p.name, time)
        add_segment(segments, p.name, time, time + 1)
        time += 1
        remaining[p.name] -= 1
        if remaining[p.name] == 0:
            finish[p.name] = time
    return calculate(processes, segments, first, finish)


def calculate(processes, segments, first, finish):
    rows = []
    for p in processes:
        turnaround = finish[p.name] - p.arrival
        waiting = turnaround - p.burst
        response = first[p.name] - p.arrival
        rows.append((p.name, p.arrival, p.burst, finish[p.name], turnaround, waiting, response))
    n = len(rows)
    avg = {
        "turnaround": sum(row[4] for row in rows) / n,
        "waiting": sum(row[5] for row in rows) / n,
        "response": sum(row[6] for row in rows) / n,
    }
    idle = sum(end - start for name, start, end in segments if name == "IDLE")
    total = max(end for _, _, end in segments)
    busy_segments = [name for name, _, _ in segments if name != "IDLE"]
    switches = sum(a != b for a, b in zip(busy_segments, busy_segments[1:]))
    return {"segments": segments, "rows": rows, "avg": avg, "idle": idle,
            "utilization": 100 * (total - idle) / total, "end": total,
            "switches": switches}


def print_result(title, result):
    print(f"\n=== {title} ===")
    print("Gantt: " + " | ".join(f"{name} {start}-{end}" for name, start, end in result["segments"]))
    print(f"{'Proc':<6}{'Arrival':>8}{'Burst':>7}{'Finish':>8}{'Turn':>8}{'Wait':>8}{'Resp':>8}")
    for name, arrival, burst, finish, turnaround, waiting, response in result["rows"]:
        print(f"{name:<6}{arrival:>8}{burst:>7}{finish:>8}{turnaround:>8}{waiting:>8}{response:>8}")
    a = result["avg"]
    print(f"Averages: turnaround={a['turnaround']:.2f}, waiting={a['waiting']:.2f}, response={a['response']:.2f}")
    print(f"CPU idle={result['idle']}, utilization={result['utilization']:.2f}%, switches={result['switches']}")


def main():
    processes = load_processes("input.txt")
    first = fcfs(processes)
    second = srtf(processes)
    print("CPU SCHEDULING SIMULATOR | GROUP FZGN | FCFS vs SRTF")
    print_result("FCFS", first)
    print_result("SRTF", second)
    print("\n=== COMPARISON (lower is better) ===")
    for key in ("waiting", "turnaround", "response"):
        a, b = first["avg"][key], second["avg"][key]
        better = "FCFS" if a < b else "SRTF" if b < a else "TIE"
        print(f"{key.capitalize():<11} FCFS={a:.2f} SRTF={b:.2f} Winner={better}")


if __name__ == "__main__":
    main()
