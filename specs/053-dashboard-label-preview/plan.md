# Plan: 053-dashboard-label-preview

**Branch**: `cursor/dashboard-rater-preview-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Add a lean per-system Av1/Av2 label preview to the dashboard snapshot. Version **0.53.0**.

## Technical approach

| Area | Change |
|---|---|
| `DashboardQuery` | Light SQL: item keys + final impact/operation per role |
| `DashboardService` / Snapshot | `labelPreview` grouped by system + agree helper |
| `DashboardModel` | Expose `labelPreview` |
| Admin UI | New panel: mat-expansion per system, compact table |
| Tests | Dashboard API asserts structure; UI smoke if practical |
| Version | `0.53.0` / `0.53.0+dev` |

## Out of scope

- Changing export formats; drafts; PII; cloud / 1.0.
