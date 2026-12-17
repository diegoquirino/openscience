# Plan: 056-label-preview-screen

**Branch**: `cursor/admin-labels-preview-a4fd` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Extract label preview from dashboard into `vd:label-preview` + `/admin/label-preview` with 055 color tags; menu/card only on dashboard. Version **0.56.0** + clean staging.

## Technical approach

| Area | Change |
|---|---|
| Backend | `LabelPreviewController` + keep build logic (move or reuse `DashboardService.labelPreview`); strip from dashboard Snapshot/Model |
| Frontend | New admin page; remove dashboard panel; cards/menu; tag cells |
| Tests | Move/adapt DashboardTest preview cases; EntryPoint link; UI specs |
| Version | `0.56.0` / `0.56.0+dev`; wipe staging 8080 |

## Out of scope

- Export format changes; cloud / 1.0.
