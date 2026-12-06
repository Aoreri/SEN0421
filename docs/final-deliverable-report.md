# SDS-06 — Final Project Deliverable Report

**Plan items:** PLN-38, PLN-41  
**Project:** SDS-06 — Agile Test and Defect Tracking System  
**Version:** v1.0.0  
**Updated:** 6 December 2026  
**Status:** Final.

## Executive summary

SDS-06 is a web-based system for requirements traceability, test planning, test execution, defect lifecycle management, release criteria, imports, metrics and test documentation. It consists of a React/TypeScript frontend (Turkish/English), a FastAPI backend, a SQLAlchemy/Alembic persistence layer on PostgreSQL 16, a Docker Compose environment and a GitHub Actions verification and release pipeline.

All planned work items PLN-01 to PLN-40 are merged to `main`. After the 27 November report, the last open requirement FR-REQ-02 was implemented, NFR-REQ-01 and NFR-REQ-02 were measured, PDF rendering was inspected in the backend container, and v1.0.0 was tagged and released (GitHub Release plus GHCR images).

- Live demo: <https://demo.sds06iku-522602a2.sslip.io/>
- Demo video: <https://www.youtube.com/watch?v=1D5P8kdMSaI>

## 1. Delivered system

Four roles (Admin, Test Lead, Tester, Developer) with project membership. Integrated features:

- JWT login; authentication and role checks on all read and write endpoints; Tester/Developer see only member projects; Admin manages non-Admin accounts.
- Project, release, sprint and requirement catalogue; test suites and test cases with ordered steps and mandatory requirement links (many-to-many traceability matrix).
- Test runs and executions (Passed/Failed/Blocked/Skipped), defect creation from failed executions.
- Server-enforced defect transitions, append-only history (PostgreSQL trigger), verified closure.
- Metrics dashboard with release/sprint filters; release exit gate with configurable criteria and waivers.
- **Release requirement results (FR-REQ-02):** per requirement, linked test-case count and Passed/Failed/Blocked/Skipped/Not Run counts from the release's latest results.
- JUnit XML and Cobertura imports; deduplicated automatic defects from failed JUnit results.
- IEEE 829 documents with HTML/PDF export and snapshots: Test Plan (Draft → In Review → Approved), Test Incident Report, Test Log, Test Summary Report.
- Docker Compose deployment with health checks; tag-triggered release workflow (GHCR images, report attachment, SHA-256 manifest).

## 2. Verification summary

| Evidence | Result |
|---|---|
| Backend pytest (SQLite) | 358 passed, 3 PostgreSQL-only skipped |
| Backend PostgreSQL 16 CI job | `alembic upgrade head` + full suite green on `main` |
| Ruff / mypy / Bandit | Clean; Bandit 0 High / 0 Medium |
| Frontend ESLint / typecheck / build / unit | Clean; npm audit 0 vulnerabilities in production dependencies (see §8 note) |
| Playwright E2E on Docker Compose | 3 / 3 scenarios pass |
| Unit coverage of `main.py`, `runs.py`, `metrics.py` | 100% line and branch each (PLN-35) |
| Dashboard at 10,000 executions | max 0.43 s (< 2 s) |
| Document generation | Test Plan PDF max 2.28 s (< 10 s) |
| NFR-REQ-01 (200 req. / 1,000 cases) | p95 33.8 ms (≤ 2 s) |
| NFR-REQ-02 Compose start-up | 64 s, all services healthy (≤ 10 min) |
| Container PDF inspection | 4 report types, WeasyPrint 63.1, 2–3 pages each; Test Log overflow fixed |

Details: `ieee-1012-verification-results.md`, `pln35-quality-measurements.md`, `nfr-req-measurements.md`, `test-summary-report-v1.0.md`.

## 3. ISO/IEC 25010 product quality evaluation

See `iso-25010-quality-evaluation.md` (§0 final status). Functional suitability, performance efficiency, security, reliability, maintainability and compatibility are evidenced with measurements or tests. Interaction capability is partly evidenced (E2E flows, bilingual UI; no formal WCAG study). This is an evidence-based project assessment, not a certification.

## 4. IEEE 1012 verification and validation

See `ieee-1012-verification-results.md` (§0 final status). V-01 to V-15 are closed.

## 5. Standards alignment

`standards-compliance-checklist.md` maps the project to ISO/IEC/IEEE 12207, ISO/IEC/IEEE 29148:2018, IEEE 1016, ISO/IEC/IEEE 29119-2/-3, legacy IEEE 829 artefact names, IEEE 1012-2024 and ISO/IEC 25010:2023. The mapping is tailored to the academic scope.

## 6. Retrospective

See `retrospective.md`. Main lessons: plan-item traceability from commit to requirement, server-side rule enforcement, measuring before claiming, and coordinating parallel migrations.

## 7. Final demonstration video

Recorded from the integrated application following `demo-video-script.md` and published at <https://www.youtube.com/watch?v=1D5P8kdMSaI>.

## 8. Final acceptance checklist

- [x] All planned PRs reviewed and merged to `main` (PLN-28 to PLN-40).
- [x] Alembic migrations form one linear chain (`0001` → `0012_pln40`); PostgreSQL 16 `alembic upgrade head` passes.
- [x] Backend Ruff, mypy, pytest, PostgreSQL tests, frontend lint, typecheck and build pass on `main`.
- [x] Read-endpoint authentication and security scans integrated (Bandit, npm audit).
- [x] Test Incident Report, Test Log, Test Summary Report and Test Plan PDFs generated and inspected in the backend container.
- [x] FR-REQ-02 implemented and NFR-REQ-01 measured (p95 33.8 ms).
- [x] NFR-REQ-02 Compose start-up time recorded (64 s).
- [x] v1.0.0 released — GitHub Release published with the verified bundle (reports, manifest, SHA256SUMS, evidence; <https://github.com/Aoreri/SEN0421/releases/tag/v1.0.0>) and both images tagged on GHCR (`ghcr.io/aoreri/sen0421/backend:v1.0.0`, `ghcr.io/aoreri/sen0421/frontend:v1.0.0`) after the release owner approved publication in the `release-production` environment.
- [x] Demo video recorded and published.
- [x] Original R1–R8 wording inserted from the research report §2 (SRS §3.7, RTM §2, demo data).

**Note on the npm audit gate (6 December 2026):** advisory GHSA-ghv9-86vm-4v8m (critical) affects `cross-spawn` 7.0.0–7.1.0, which the frontend reaches only through the ESLint development toolchain. No patched release exists (7.0.6 is the latest) and the issue only applies to Windows command spawning. The CI gate therefore audits production dependencies (`npm audit --omit=dev --audit-level=high`, 0 findings); the full audit should be restored once a patched `cross-spawn` is published.

## 9. Report references

- `srs.md` — SRS v1.2.
- `software-design-description.md` — SDD v1.0.
- `requirements-traceability-matrix-v2.md` — RTM v2.1.
- `installation-and-user-guide.md` — installation and usage.
- `iso-25010-quality-evaluation.md`, `ieee-1012-verification-results.md`, `standards-compliance-checklist.md`, `retrospective.md`.
- `pln35-quality-measurements.md`, `nfr-req-measurements.md` — measurements.
- `demo-video-script.md`, `test-summary-report-v1.0.md`.
