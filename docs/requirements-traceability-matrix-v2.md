# SDS-06 — Requirements Traceability Matrix (RTM) v2

**Plan item:** PLN-37  
**Version:** 2.1 — v1.0 baseline  
**Prepared:** 22 November 2026 · **Updated:** 6 December 2026 (FR-REQ-02, NFR-REQ-01/02 closed; PLN-28–PLN-40 integrated)  
**Companion documents:** `srs.md`, `software-design-description.md`, `test-plan.md`, `test-case-specification-workflow.md`, `metric-definitions.md`

## 1. Purpose and rules

This RTM maps each project-level functional/non-functional requirement to its responsible software module and verification test or measurement. It supplements rather than replaces the course's original R1–R8 identifiers.

**Status meanings:**
- **Integrated:** implementation and referenced tests are present on `main`.
- **In review:** implementation is on an open PR branch; it is not yet an integrated baseline feature.
- **Gap:** the requirement is understood but the feature or evidence is missing.
- **Needs source confirmation:** the original approved requirement text is unavailable; only a provisional project-area mapping is shown.

Test names below are repository test function identifiers unless explicitly described as a planned measurement. A passing test verifies the behavior covered by that test; it does not by itself establish complete standards conformance.

## 2. Course-level R1–R8 matrix

Original wording and source column from the SDS-06 Technology and Prior-Art Research Report, §2 (22 October 2026).

| Requirement | Original requirement (source) | Module / data | Verification evidence | Status |
|---|---|---|---|---|
| R1 | Create, version and approve test plans containing scope, items, approach, schedule, responsibilities and risks. (Output 1) | `app/test_plans.py`, `test_plans`, `test_plan_snapshots`, Jinja2 renderer. | `test_test_plan_crud_and_workflow`; `test_test_plan_snapshots_and_html_pdf_export`. | Integrated on `main`. Wording confirmed against the source. |
| R2 | Author test cases and suites with steps, expected results, priority and requirement links; execute them in test runs and record results. (Test case writing) | `app/projects.py`, `app/runs.py`, `test_suites`, `test_cases`, `test_case_requirements`, `test_runs`, `test_executions`. | `test_test_suite_crud`; `test_test_case_crud_and_specification_fields`; `test_test_case_and_suite_validation_and_conflicts`; `test_test_run_and_execution_lifecycle`. | Integrated. Wording confirmed against the source. |
| R3 | Generate a test plan and a test summary report as PDF/HTML following the IEEE 829 outline. (Output 1) | `test_plans.py`, `test_reports.py`, `summary_reports.py`, Jinja2 + WeasyPrint templates. | `test_test_plan_snapshots_and_html_pdf_export`; `test_incident_report_snapshots_and_html_pdf_export`; `test_test_log_snapshots_and_html_pdf_export`; `test_test_summary_report_snapshots_and_html_pdf_export`. | Integrated; PDFs inspected in the backend container (`docs/nfr-req-measurements.md`). Wording confirmed against the source. |
| R4 | Manage defects through Open, In Progress, Resolved, Closed (plus Reopen) with enforced transitions, roles and an audit trail. (Output 2) | `main.py`, `runs.py`, `defects`, `defect_history`, `test_executions`, `execution_defects`. | `test_defect_lifecycle_and_history`; `test_defect_close_requires_passed_verification_execution`; `test_all_lifecycle_transitions_and_history`; `test_postgresql_history_is_append_only`. | Core lifecycle, gate and Test Incident Report integrated. Wording confirmed against the source. |
| R5 | Display test coverage and success metrics (pass rate, requirement coverage, defect trends, code coverage) per release and per sprint. (Output 3) | `metrics.py`, dashboard components, `coverage_imports.py`, metric definitions. | `test_seed_and_metrics`; `test_release_aggregates_no_fanout_and_first_resolution`; `test_period_cohort_and_exclusive_end`; `test_empty_and_legacy_contract`; `test_import_persists_metadata_and_linked_junit_evidence`. | Core metrics/dashboard/coverage and sprint-specific filtering integrated. Wording confirmed against the source. |
| R6 | Import automated test results from CI pipelines and link them to test cases. (Test automation) | `junit.py`, `junit_imports.py`, `cobertura.py`, `coverage_imports.py`, import snapshot tables. | `test_import_persists_metadata_mapping_outcomes_and_unmatched_report`; `test_other_project_cases_are_reported_unmatched_and_reads_are_scoped`; `test_bad_report_rejects_every_result_atomically`; `test_counters_are_computed_from_lines_and_method_lines_are_not_double_counted`; `test_import_persists_metadata_and_linked_junit_evidence`. | Integrated. Wording confirmed against the source. |
| R7 | Manage releases: define a release, check exit criteria (open critical defects, pass rate threshold) and record the release decision. (Release publishing) | `projects.py`, `Release`, `release_gate_out`, release requirement results, `summary_reports.py`, `ReleasesPage.tsx`. | `test_release_exit_gate_criteria_waiver_and_status`; `test_release_gate_isolates_projects`; `test_release_requirement_results_use_latest_release_execution`; `test_test_summary_report_snapshots_and_html_pdf_export`. | Integrated. Wording confirmed against the source. |
| R8 | Role-based access control and full history of changes to plans, cases, runs and defects. (Process quality / traceability) | `auth.py`, `access.py` project membership (PLN-40), protected route dependencies, `defect_history` PostgreSQL trigger. | `test_project_members.py` (PLN-40); `test_login_rejects_bad_credentials`; `test_bad_tokens_are_rejected`; `test_mutations_require_login_and_role`; `test_postgresql_history_is_append_only`; PR #39 security checks. | Integrated; wording confirmed against the source. |

## 3. Functional requirement traceability

| SRS requirement | Responsible module / design element | Verification ID / exact test evidence | Status / gap |
|---|---|---|---|
| FR-AUTH-01 | `app/auth.py`, `users`, login page | `test_login_and_me`; `test_login_rejects_bad_credentials` | Integrated. |
| FR-AUTH-02 | `app/auth.py`, JWT validation | `test_login_and_me`; `test_bad_tokens_are_rejected` | Integrated. |
| FR-AUTH-03 | `auth.py` role dependencies; `access.py`; transition rules | `test_mutations_require_login_and_role`; `test_transition_roles`; `test_catalog_writes_are_role_guarded`; `test_read_endpoints_require_authentication` | Integrated (PLN-29, PR #39). |
| FR-CAT-01 | `projects.py`, `Project` | `test_project_crud`; `test_delete_with_dependents_is_rejected` | Integrated. |
| FR-CAT-02 | `projects.py`, `Release` | `test_release_crud`; `test_duplicate_release_version_conflicts` | Integrated. |
| FR-CAT-03 | `projects.py`, `Requirement` | `test_requirement_crud`; `test_invalid_writes` | Integrated. |
| FR-CASE-01 | `projects.py`, `TestSuite` | `test_test_suite_crud`; `test_test_case_and_suite_validation_and_conflicts` | Integrated. |
| FR-CASE-02 | `projects.py`, `TestCase` | `test_test_case_crud_and_specification_fields`; `test_test_case_and_suite_validation_and_conflicts` | Integrated. |
| FR-TRACE-01 | `test_case_requirements` M:N relation | `test_traceability_is_many_to_many_and_replaceable`; `test_seed_traceability_matches_test_case_requirement` | Integrated. |
| FR-TRACE-02 | relationship validation in `projects.py` | `test_traceability_rejects_bad_input`; `test_test_case_and_suite_validation_and_conflicts` | Integrated. |
| FR-REQ-01 | `resolve_case_relations` in `projects.py` | `test_test_case_and_suite_validation_and_conflicts` (empty-link create/update returns 422) | Integrated. |
| FR-REQ-02 | `GET /api/releases/{id}/requirement-results` in `projects.py`; `ReleasesPage.tsx` table | `test_release_requirement_results_use_latest_release_execution`; NFR-REQ-01 measurement | Integrated (6 December 2026). |
| FR-RUN-01 | `runs.py`, `TestRun`, `TestExecution` | `test_test_run_and_execution_lifecycle`; `test_test_run_validation_and_roles` | Integrated. |
| FR-RUN-02 | `runs.py` execution result endpoint | `test_test_run_and_execution_lifecycle` | Integrated. |
| FR-RUN-03 | `execution_defects` and execution defect route | `test_test_run_and_execution_lifecycle`; `test_defect_close_requires_passed_verification_execution` | Integrated. |
| FR-DEF-01 | Defect creation in `main.py` | `test_defect_lifecycle_and_history`; `test_validation` | Integrated. |
| FR-DEF-02 | `DefectTransition`, role rules | `test_transition_roles`; `test_denied_transitions_write_no_history`; `test_unknown_status_is_rejected_without_history_change` | Integrated. |
| FR-DEF-03 | PostgreSQL-protected `defect_history` | `test_defect_lifecycle_and_history`; `test_postgresql_history_is_append_only` | Integrated. |
| FR-DEF-04 | Verification gate in defect transition flow | `test_defect_close_requires_passed_verification_execution` | Integrated. |
| FR-MET-01 | `main.py` `/api/metrics` | `test_seed_and_metrics`; `test_metrics_handle_unexecuted_tests`; `test_metrics_handle_no_test_cases` | Integrated. |
| FR-MET-02 | `metrics.py` `/api/metrics/expanded` | `test_release_aggregates_no_fanout_and_first_resolution`; `test_period_cohort_and_exclusive_end`; `test_project_and_release_membership_are_distinct`; `test_reopen_day_is_visible_without_double_counting_active_defects` | Integrated. |
| FR-REL-01/02/03 | `projects.py`, `Release`, release gate | `test_release_exit_gate_criteria_waiver_and_status`; `test_release_gate_isolates_projects` | Integrated. |
| FR-IMP-01 | `junit.py`, `junit_imports.py` | `test_import_persists_metadata_mapping_outcomes_and_unmatched_report`; `test_bad_report_rejects_every_result_atomically`; `test_repeated_case_keys_and_repeated_imports_are_not_silently_dropped` | Integrated. |
| FR-IMP-02 | `cobertura.py`, `coverage_imports.py` | `test_counters_are_computed_from_lines_and_method_lines_are_not_double_counted`; `test_invalid_or_inconsistent_reports_are_rejected`; `test_import_persists_metadata_and_linked_junit_evidence` | Integrated. |
| FR-PLAN-01 | `test_plans.py`, `TestPlan` | `test_test_plan_crud_and_workflow`; `test_test_plan_validation_and_dependents` | Integrated. |
| FR-PLAN-02 | `TestPlanSnapshot` | `test_test_plan_snapshots_and_html_pdf_export`; `test_test_plan_snapshot_isolates_projects` | Integrated. |
| FR-PLAN-03 | Jinja2 Test Plan renderer and export route | `test_test_plan_snapshots_and_html_pdf_export`; container PDF inspection (WeasyPrint 63.1, 3 pages) | Integrated. |
| FR-DOC-01 | `test_reports.py`, incident/log templates | `test_incident_report_snapshots_and_html_pdf_export`; `test_test_log_snapshots_and_html_pdf_export` | Integrated (PLN-39, PR #37). |
| FR-DOC-02 | `summary_reports.py`, summary template | `test_test_summary_report_snapshots_and_html_pdf_export`; `test_summary_report_labels_release_scoped_pass_rate_and_gate_basis` | Integrated (PLN-30, PR #38). |
| FR-SPR-01 | `Sprint` model, sprint CRUD, metrics filter | `test_sprint_crud_validation_roles_and_dependents`; `test_sprint_based_metrics_filtering_and_window_defaults` | Integrated (PLN-28, PR #34). |
| FR-REL-04 | `.github/workflows/release.yml`, release bundle generator | `test_release_verification.py`; `test_release_evidence.py`; v1.0.0 tag workflow | Integrated (PLN-36, PR #46/#49); v1.0.0 tag created 6 December 2026. |

## 4. Non-functional requirement traceability

| SRS requirement | Module / quality control | Verification evidence | Status |
|---|---|---|---|
| NFR-REQ-01 | `GET /api/releases/{id}/requirement-results`; `quality/fr_req_02_benchmark.py` | 200 requirements, 1,000 test cases, 30 HTTP samples: p95 33.8 ms (`docs/nfr-req-measurements.md`, `docs/evidence/fr-req-02-performance.json`) | Met (≤ 2 s). |
| NFR-REQ-02 | `docker-compose.yml`, service health checks, user guide | `build --no-cache --pull` + `up -d --wait` on an empty Compose project: 64 s, all services healthy, no manual step (`docs/nfr-req-measurements.md`) | Met (≤ 10 min); base images were already present locally. |
| NFR-SEC-01 | bcrypt, HS256 JWT, role dependencies, project membership | `test_login_rejects_bad_credentials`; `test_bad_tokens_are_rejected`; `test_mutations_require_login_and_role`; `test_read_endpoints_require_authentication`; CI Bandit (0 High/Medium) and npm audit (0) | Integrated. |
| NFR-REL-01 | `DefectHistory`, PostgreSQL trigger | `test_postgresql_history_is_append_only`; lifecycle/history integration tests | Integrated. |
| NFR-MAINT-01 | Layered modules, Ruff, mypy, pytest, frontend checks | CI jobs on `main`; ≥80% unit coverage gate (PLN-35) | Integrated. |
| NFR-TRACE-01 | `test_case_requirements`, API validation | `test_traceability_is_many_to_many_and_replaceable`; `test_traceability_rejects_bad_input`; `test_test_case_and_suite_validation_and_conflicts` | Integrated. |
| NFR-OBS-01 | Metrics and report payloads | Metric API tests; Test Plan / Incident / Log / Summary snapshot and export tests | Integrated. |

## 5. Coverage gaps and closure actions

| # | Action | Status (6 December 2026) |
|---|---|---|
| 1 | Obtain the original approved R1–R8 wording and course-owner confirmation. | Closed — wording taken from the research report §2 and inserted in §2 and the demo data. |
| 2 | Implement FR-REQ-02 with API and integration tests. | Closed — endpoint, UI table and test integrated. |
| 3 | Measure NFR-REQ-01 with 200 requirements / 1,000 test cases and p95. | Closed — p95 33.8 ms. |
| 4 | Measure NFR-REQ-02 Compose start-up time. | Closed — 64 s. |
| 5 | Merge report/security/sprint/release PRs; verify the Alembic chain. | Closed — PLN-28–PLN-40 merged; linear chain to `0012_pln40`; CI green. |
| 6 | Verify target-container PDF output. | Closed — four report types rendered by WeasyPrint 63.1 in the backend container and inspected; Test Log table overflow fixed (landscape page). |
