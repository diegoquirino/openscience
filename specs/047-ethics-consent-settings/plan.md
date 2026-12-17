# Plan: 047-ethics-consent-settings

**Branch**: `047-ethics-consent-settings` | **Date**: 2026-12-17 | **Spec**: [spec.md](./spec.md)

## Summary

Ethics status (submitted/approved), CEP contact fields, and a consent-official flag in admin settings; invite templates and consent UI adapt. Version **0.47.0**.

## Technical approach

| Area | Change |
|---|---|
| Flyway V15 | New `config` columns + UPDATE seed templates with placeholders; HUAC/UFCG defaults; `ethics_status=submitted`; `consent_official=0`. |
| Domain | `EthicsStatus` enum; extend `InviteSettings` record; validate on save. |
| Renderer | New placeholders; pt-BR phrases for submitted/approved and `tcle_status`. |
| API | Extend `EmailSettingsRequest` / `EmailSettingsModel`; ConsentText/Model get `provisional`. |
| Admin UI | Ethics section + consent official toggle; restore CAAE/URL fields; expand intro placeholders list. |
| Consent UI | Provisional notice when `form.provisional`. |
| Tests | Renderer unit; settings API round-trip; consent model / component; `i18n:check`. |
| Version | `0.47.0` / `0.47.0+dev`. |

## Out of scope

- Rewriting published TCLE body text automatically; cloud / 1.0; changing study-open rules beyond the provisional notice.
