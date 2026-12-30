# Changelog

## 1.17.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.16.0 — work-in-progress checkpoint

## 1.16.1 — work-in-progress checkpoint

- Fix criteria_summary status tracking bug in `backend/app/services/comparison.py`: Added `"unknown": 0` field to capture criteria with statuses outside the expected set (`passed`, `failed`, `pending`, `in_progress`, `waived`). Added `else: criteria_summary["unknown"] += 1` branch to ensure sum of status counters equals `total`, preventing silent data loss when criteria have unexpected status values.

Partial code published for continued development. Known issues: STATUS.md.

## 1.15.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.14.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### 1.4.0 checkpoint improvement

- Add comparison export button to download side-by-side release comparison data as JSON.
- Add CSS styling for risk trend chart (sparkline bars, labels, values) in comparison panel.
- All backend (34) and frontend (7) tests pass; frontend builds successfully.

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### 1.2.0 checkpoint improvement

- Enhance release notes preview modal with structured tabbed interface (Overview, Criteria, Blockers, Approvals, Risk).
- Replace raw JSON dump with formatted tables for criteria (with required/evidence columns), blockers (with resolution), approvals (with revision/comment), and risk assessment (with metrics, factors, recommendations, scoring features).
- Add status badges with color coding (passed/resolved/approved=green, failed/rejected=red, open=amber).
- Update frontend test to verify tabbed navigation and content rendering.

## 1.1.0 — 2026-10-15

- Add in-app release notes preview modal for reviewing generated notes before export or release.
- Fetch and render structured release notes including criteria, blockers, approvals, and risk assessment.
- Add "Preview release notes" button to Insights panel with modal overlay and loading state.

- Add interactive release search and lifecycle status filtering to the workspace dashboard.
- Support keyword queries across release names and descriptions with reactive filter reset.
- Filter releases by lifecycle status (`draft`, `in_review`, `approved`, `released`, `cancelled`) with filter-aware pagination and empty states.
- Optimize criteria and blocker summary querying in backend release retrieval.
- Add comprehensive backend and frontend test suites for search, status filtering, and query combinations.

## [1.0.0] - 2026-10-09

- Track release criteria, reviewed evidence, blockers, owners, and risk acceptance.
- Require independent approval of the current evidence revision before approval or release.
- Freeze approved and released evidence; return approved releases to review before editing.
- Commit mutations, snapshots, and audit entries together; reject stale approval evidence.
- Provide deterministic risk diagnostics, keyword classification, bounded optional model advice, and JSON/Markdown/CSV exports.
- Add OIDC PKCE login with opaque cookie sessions, CSRF protection, role checks and local-only demo mode.
- Package the FastAPI backend and React/TypeScript frontend with Docker and CI.
### 1.6.0 checkpoint improvement

- Fix "Compare Releases" button on releases list to correctly switch to Compare tab and show comparison panel (was setting unused `showCompare` state).
- All backend (34) and frontend (7) tests pass; frontend builds successfully.

## 1.9.1 — work-in-progress checkpoint

- Add test coverage for comparison API with releases having different criteria sets (backend/tests/test_release_comparison.py)
- Improve robustness of `required` field in comparison delta by wrapping with `bool()` in backend/app/services/comparison.py
- All backend (35) and frontend (7) tests pass; frontend builds successfully.
