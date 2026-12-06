"""NFR-REQ-01 ölçümü: 200 gereksinim / 1.000 test vakası ile FR-REQ-02 sürüm raporunun p95 süresi.

Yalnızca atılabilir, DEMO_MODE=1 ile açılmış bir Docker Compose yığınına karşı çalıştırın
(demo hesapları ve demo1234 parolası kullanılır). Betik yeni bir proje oluşturur, başka veriyi silmez.

    python quality/fr_req_02_benchmark.py http://localhost:8000 docs/evidence/fr-req-02-performance.json
"""
import json
import math
import platform
import statistics
import sys
import time
import urllib.request
from datetime import UTC, datetime

BASE, OUT = sys.argv[1].rstrip("/"), sys.argv[2]
REQS, CASES, SAMPLES, LIMIT_MS = 200, 1000, 30, 2000.0
STATUSES = ["Passed"] * 7 + ["Failed", "Blocked", "Skipped"]


def call(method, path, body=None, token=None):
    req = urllib.request.Request(BASE + path, method=method, data=None if body is None else json.dumps(body).encode())
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
    return json.loads(raw) if raw else None


def p95(xs):
    s = sorted(xs)
    return s[math.ceil(0.95 * len(s)) - 1]  # en yakın üst sıra yöntemi (PLN-35 ile aynı)


assert p95(list(range(1, 21))) == 19 and p95([5.0]) == 5.0

token = call("POST", "/api/auth/login", {"username": "testlead", "password": "demo1234"})["access_token"]
tag = datetime.now(UTC).strftime("%m%d%H%M%S")
project = call("POST", "/api/projects", {"name": f"NFR-REQ-01 {tag}"}, token)
pid = project["id"]
release = call("POST", "/api/releases", {"project_id": pid, "version": "v1.0-bench"}, token)
t0 = time.perf_counter()
req_ids = [f"B{tag[-6:]}R{i:03d}" for i in range(REQS)]
for i, rid in enumerate(req_ids):
    call("POST", "/api/requirements", {"id": rid, "project_id": pid, "title": f"Benchmark requirement {i}"}, token)
case_ids = [f"B{tag[-6:]}C{i:04d}" for i in range(CASES)]
for i, cid in enumerate(case_ids):
    # Her vaka 1 veya 2 gereksinime bağlı: 1.500 bağlantı, her gereksinimde 7–8 vaka.
    links = sorted({req_ids[i % REQS], req_ids[(i * 7 + 3) % REQS]} if i % 2 else {req_ids[i % REQS]})
    call("POST", "/api/test-cases", {"id": cid, "title": f"Benchmark case {i}", "requirements": links}, token)
executions = 0
for chunk in range(0, CASES, 250):
    ids = case_ids[chunk:chunk + 250]
    run = call("POST", "/api/test-runs", {"name": f"Bench run {chunk}", "project_id": pid,
                                          "release_id": release["id"], "test_case_ids": ids}, token)
    for j, ex in enumerate(run["executions"]):
        if (chunk + j) % 10 == 9:
            continue  # her 10 vakadan biri sürümde Not Run kalır
        call("POST", f"/api/test-runs/{run['id']}/executions/{ex['id']}",
             {"status": STATUSES[(chunk + j) % len(STATUSES)]}, token)
        executions += 1
seed_s = time.perf_counter() - t0

samples, body = [], None
for _ in range(SAMPLES):
    s = time.perf_counter()
    body = call("GET", f"/api/releases/{release['id']}/requirement-results", token=token)
    samples.append((time.perf_counter() - s) * 1000)
rows = body["requirements"]
assert len(rows) == REQS and sum(r["test_case_count"] for r in rows) == 1500
assert all(r["test_case_count"] == r["passed"] + r["failed"] + r["blocked"] + r["skipped"] + r["not_run"] for r in rows)

result = {
    "requirement": "NFR-REQ-01 / FR-REQ-02",
    "measured_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
    "endpoint": "GET /api/releases/{id}/requirement-results (HTTP, Docker Compose backend + PostgreSQL 16)",
    "dataset": {"requirements": REQS, "test_cases": CASES, "requirement_links": 1500,
                "release_executions_with_result": executions, "seed_seconds": round(seed_s, 1)},
    "samples_ms": [round(x, 3) for x in samples],
    "first_ms": round(samples[0], 3), "median_ms": round(statistics.median(samples), 3),
    "p95_ms": round(p95(samples), 3), "max_ms": round(max(samples), 3), "limit_p95_ms": LIMIT_MS,
    "passed": p95(samples) <= LIMIT_MS,
    "client": {"os": platform.platform(), "python": platform.python_version()},
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
print(json.dumps({k: result[k] for k in ("first_ms", "median_ms", "p95_ms", "max_ms", "passed")}))
