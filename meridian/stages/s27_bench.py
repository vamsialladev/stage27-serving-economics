"""How fast this app answers on this computer, with 1 to 16 clients at once.

The working repository has a command for it, `python -m meridian bench --stage 27`. This copy has not."""

from __future__ import annotations

import http.client
import json
import os
import platform
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from meridian import paths
from meridian.core import exports
from meridian.stages import s23_pipeline
from meridian.stages.s27_capacity import percentile
from meridian.stages.s27_config import MEASURED, SOFTWARE
from meridian.stages.s27_workload import workload

CLIENTS = (1, 2, 4, 8, 16)


def summarize(times: list[tuple[float, int]], clients: int, seconds: float) -> dict[str, Any]:
    """A failed request counts as an error, and its time stays in the figures."""
    ms = [t * 1000 for t, _ in times]
    return {
        "clients": clients,
        "requests": len(times),
        "errors": sum(code != 200 for _, code in times),
        "requests_per_second": round(len(times) / seconds) if seconds else None,
        **{f"p{int(q * 100)}_ms": round(percentile(ms, q) or 0, 1) for q in (0.5, 0.95, 0.99)},
    }


def run(folder: Path, total: int = 400, clients: tuple[int, ...] = CLIENTS) -> list[dict[str, Any]]:
    from meridian.stages import s27_pipeline
    from meridian.web import server

    got = exports.read(23, ("representative_tasks",))
    if got["problems"]:
        raise RuntimeError("Stage 23's export is missing or changed. Run the demo first.")
    ids = [t["task_id"] for t in workload(got["records"]["representative_tasks"])["tasks"]]
    path = folder / "bench.db"
    s27_pipeline.fresh(path)
    srv = server.make_server(path)
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    def one(i: int) -> tuple[float, int]:
        start = time.perf_counter()
        try:
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=30)
            c.request(
                "GET", f"/api/v1/stage27/tasks/{ids[i % len(ids)]}/route", headers={"X-Meridian-User": "u-etec-ops"}
            )
            r = c.getresponse()
            r.read()
            c.close()
            return time.perf_counter() - start, r.status
        except OSError:
            return time.perf_counter() - start, 599

    try:
        for i in range(20):  # the first requests load the classifier
            one(i)
        out = []
        for n in clients:
            begin = time.perf_counter()
            with ThreadPoolExecutor(n) as pool:
                times = list(pool.map(one, range(total)))
            out.append(summarize(times, n, time.perf_counter() - begin))
        return out
    finally:
        srv.shutdown()
        srv.server_close()
        srv.RequestHandlerClass.app.desk.provider.close()
        srv.RequestHandlerClass.app.db.close()


def main() -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        loads = run(Path(tmp))
    body = {
        "label": MEASURED,
        "loads": loads,
        "what": "GET one task: the rule, then the small classifier",
        "error": "any status but 200, or no reply. The answers were not checked here",
        "machine": {
            "system": platform.system(),
            "python": platform.python_version(),
            "cpus": os.cpu_count(),
            "gpu": "none used",
        },
        "software": SOFTWARE,
        "limits": "One laptop, one process, client and server on the same machine, with other programs running, "
        "measured once. It says nothing about a hosted service or a language model.",
        "command": "python -m meridian bench --stage 27",
    }
    s23_pipeline.write_json(paths.reports(27) / "bench.json", body)
    print(json.dumps(body, indent=2))
    return 0 if not any(x["errors"] for x in loads) else 1
