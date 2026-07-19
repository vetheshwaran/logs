# log-report — Harbor task (fixed)

A small Terminal-Bench 2 (Harbor) task: parse an Apache-style access log
into a JSON summary report. The task authoring shipped with several bugs;
this README documents what was wrong and how it was fixed.

## Task summary

- **Input:** `/app/access.log` (Apache-style combined log lines)
- **Output:** `/app/report.json` with keys `total_requests`, `unique_ips`, `top_path`
- **Expected values for the bundled log:** `total_requests=6`, `unique_ips=3`, `top_path=/index.html`

## Directory layout

```
log-report/
├── task.toml               task metadata, resource limits, artifact path
├── instruction.md           what the agent is told to do
├── environment/
│   ├── Dockerfile           builds the agent's container
│   ├── access.log           the input log
│   └── solution_hint.py     reference implementation — kept for authoring
│                            reference only, NOT copied into the image
├── solution/
│   ├── solve.py             oracle solution
│   └── solve.sh             entrypoint the oracle agent runs
└── tests/
    ├── test_outputs.py      pytest verifier
    └── test.sh              runs pytest, emits ctrf.json + reward.txt
```

## Defects found and fixed

| # | Defect | Fix |
|---|---|---|
| 1 | `task.toml` `artifacts` was a bare string and pointed at `/app/out.json`, a file nothing ever wrote to | Changed to an array pointing at the real path: `artifacts = ["/app/report.json"]` |
| 2 | `environment/Dockerfile` used `FROM python:latest` (unpinned, not reproducible) | Pinned to `FROM python:3.12.4-slim` |
| 3 | Dockerfile copied `solution_hint.py` (the reference solution) straight into the agent's image | Removed that `COPY` line — the file stays in `environment/` as an authoring note but is never shipped to the agent |
| 4 | `tests/test_outputs.py` only checked that `report.json` existed and was non-empty — any garbage file would pass | Rewrote it to parse the JSON and assert `total_requests == 6`, `unique_ips == 3`, `top_path == "/index.html"` |
| 5 | Dockerfile installed `pytest-json-ctrf` but `tests/test.sh` never passed `--ctrf`, so no CTRF report was ever produced | Added `--ctrf=/app/ctrf.json` to the pytest invocation and propagate the real exit code |
| 6 | `instruction.md` never stated the output path, filename, or schema, yet the verifier hard-required an exact path | Rewritten to state the exact output path (`/app/report.json`), required keys, and an example |

### Confirmed **not** defects (checked and ruled out)

- `access.log` is not corrupted — parses cleanly as 6 well-formed lines.
- The task does not need network access to solve; `allow_internet` isn't load-bearing here.
- The oracle logic (`solve.py`) computes the correct answer — verified by hand.
- `memory_mb = 2048` is far more than this task needs.

## Running it with Harbor

**Prerequisites:** Docker running, and `uv` installed.

```bash
# 1. Install Harbor (one-time)
uv tool install harbor

# 2. From the folder containing this README's parent directory:
cd log-report

# 3. Validate the task structure
harbor tasks check .

# 4. Run the oracle solution — should PASS 100%
harbor run -p . -a oracle

# 5. Run a no-op agent — should FAIL (proves the verifier isn't gameable)
harbor run -p . --agent nop
```

Inspect results under the `jobs/` directory Harbor creates:

```bash
cat jobs/*/verifier/reward.txt   # 1 = pass, 0 = fail
cat jobs/*/ctrf.json             # structured per-test results
cat jobs/*/trial.log             # full container stdout/stderr
```

## Debugging manually (no Harbor)

```bash
docker build -t log-report-debug environment/
docker run -it --rm -v "$(pwd)/tests:/tests" -v "$(pwd)/solution:/solution" log-report-debug bash

# inside the container:
python3 /solution/solve.py
cat /app/report.json
pytest /tests/test_outputs.py -rA -v
```
