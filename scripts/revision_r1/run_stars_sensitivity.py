from __future__ import annotations

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re")
RSCRIPT = Path(r"D:\bioenv\envs\riz16s\Lib\R\bin\x64\Rscript.exe")
WORKER = (
    ROOT
    / "论文3-core_hub"
    / "Revision_20261222"
    / "scripts"
    / "revision_stars_worker.R"
)

CLUSTERS = [
    "RND_MA_05",
    "RND_WH_12",
    "RND_CROSS_02",
    "RND_MA_01",
    "GX_YZU_RICE_CLIMATE",
    "RND_MA_02",
]


def run_task(task: tuple[str, str, str, int, int]) -> str:
    cluster, side, method, start, end = task
    env = os.environ.copy()
    env["R_HOME"] = r"D:\bioenv\envs\riz16s\Lib\R"
    env["PATH"] = (
        r"D:\bioenv\envs\riz16s\Lib\R\bin\x64;"
        r"D:\bioenv\envs\riz16s\Library\bin;"
        r"D:\bioenv\envs\riz16s\Lib\R\library;"
        + env.get("PATH", "")
    )
    result = subprocess.run(
        [
            str(RSCRIPT),
            "--vanilla",
            str(WORKER),
            cluster,
            side,
            method,
            str(start),
            str(end),
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=180,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"{cluster} {side} {method} {start}-{end}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    return f"{cluster} {side} {method} {start}-{end}"


def main() -> None:
    tasks = []
    for cluster in CLUSTERS:
        for side in ("A", "B"):
            for method in ("glasso", "mb"):
                for start in (1, 5, 9, 13, 17):
                    tasks.append((cluster, side, method, start, start + 3))

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run_task, task) for task in tasks]
        for index, future in enumerate(as_completed(futures), 1):
            print(f"{index}/{len(futures)} {future.result()}", flush=True)


if __name__ == "__main__":
    main()
