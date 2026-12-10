"""WSL 리소스 수집 모듈 (Streamlit UI와 분리)."""

from __future__ import annotations

import os
import platform
import time
from dataclasses import asdict, dataclass

import psutil


@dataclass
class Snapshot:
    timestamp: float
    hostname: str
    kernel: str
    is_wsl: bool
    cpu_percent: float
    cpu_count: int
    per_cpu: list[float]
    load_avg: tuple[float, float, float]
    mem_total: int
    mem_used: int
    mem_available: int
    mem_percent: float
    swap_total: int
    swap_used: int
    swap_percent: float
    disk_total: int
    disk_used: int
    disk_free: int
    disk_percent: float
    top_processes: list[dict]

    def to_dict(self) -> dict:
        return asdict(self)


def is_wsl() -> bool:
    release = platform.release().lower()
    return "microsoft" in release or "wsl" in release or os.path.exists("/proc/sys/fs/binfmt_misc/WSLInterop")


def top_processes(n: int = 10, sort_by: str = "memory_percent") -> list[dict]:
    """메모리(또는 CPU) 점유 상위 n개 프로세스."""
    procs = []
    for p in psutil.process_iter(["pid", "name", "username", "cpu_percent", "memory_percent", "memory_info"]):
        info = p.info
        mem = info.get("memory_info")
        procs.append({
            "pid": info["pid"],
            "name": info.get("name") or "?",
            "user": info.get("username") or "?",
            "cpu_percent": round(info.get("cpu_percent") or 0.0, 1),
            "memory_percent": round(info.get("memory_percent") or 0.0, 2),
            "rss_mb": round((mem.rss if mem else 0) / 1024**2, 1),
        })
    procs.sort(key=lambda d: d.get(sort_by, 0), reverse=True)
    return procs[:n]


def collect(disk_path: str = "/", top_n: int = 10, interval: float = 0.3) -> Snapshot:
    cpu = psutil.cpu_percent(interval=interval)
    per_cpu = psutil.cpu_percent(percpu=True)
    vm, sw, du = psutil.virtual_memory(), psutil.swap_memory(), psutil.disk_usage(disk_path)
    try:
        load = os.getloadavg()
    except OSError:
        load = (0.0, 0.0, 0.0)
    return Snapshot(
        timestamp=time.time(), hostname=platform.node(), kernel=platform.release(), is_wsl=is_wsl(),
        cpu_percent=cpu, cpu_count=psutil.cpu_count() or 1, per_cpu=per_cpu, load_avg=tuple(round(x, 2) for x in load),
        mem_total=vm.total, mem_used=vm.used, mem_available=vm.available, mem_percent=vm.percent,
        swap_total=sw.total, swap_used=sw.used, swap_percent=sw.percent,
        disk_total=du.total, disk_used=du.used, disk_free=du.free, disk_percent=du.percent,
        top_processes=top_processes(top_n),
    )


def load_level(s: Snapshot) -> str:
    """LLM 없이 계산하는 로컬 부하 요약: 정상 / 주의 / 위험."""
    worst = max(s.cpu_percent, s.mem_percent, s.disk_percent, s.swap_percent if s.swap_total else 0)
    if worst >= 90:
        return "위험"
    if worst >= 70:
        return "주의"
    return "정상"


def summarize(s: Snapshot) -> str:
    gb = 1024**3
    return (
        f"WSL={s.is_wsl}, 커널={s.kernel}, CPU {s.cpu_percent:.1f}% ({s.cpu_count}코어, load {s.load_avg}), "
        f"메모리 {s.mem_used/gb:.1f}/{s.mem_total/gb:.1f}GB ({s.mem_percent:.0f}%), "
        f"스왑 {s.swap_used/gb:.1f}/{s.swap_total/gb:.1f}GB ({s.swap_percent:.0f}%), "
        f"디스크 {s.disk_used/gb:.1f}/{s.disk_total/gb:.1f}GB ({s.disk_percent:.0f}%), "
        f"상위 프로세스: " + ", ".join(f"{p['name']}({p['rss_mb']}MB)" for p in s.top_processes[:5])
    )
