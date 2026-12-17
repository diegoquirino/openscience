# Plan: 051-system-eval-order

**Branch**: `051-system-eval-order` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Admin-ordered system priority for next-task selection; document confirmation of one-block-per-system and Av1/Av2 queue pairing. Version **0.51.0**.

## Technical approach

| Area | Change |
|---|---|
| Flyway V16 | `config.system_eval_order` JSON/TEXT nullable |
| Domain | `NextTaskChooser` sorts by system rank then `queue_position` |
| Persistence | Load/save order; list distinct `item.system` |
| API | `GET/PUT /api/v1/administrator/system-order`; entry `vd:system-order` |
| Admin UI | `/admin/system-order` with move up/down + save; dashboard + menu links |
| Tests | Chooser unit; API round-trip |
| Version | `0.51.0` / `0.51.0+dev` |

## Out of scope

- Rewriting `queue_position`; changing block size; cloud / 1.0.
