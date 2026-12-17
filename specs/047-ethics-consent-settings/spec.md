# Feature Specification: Ethics status, CEP details and official consent flag

**Feature Branch**: `047-ethics-consent-settings`

**Created**: 2026-12-17

**Status**: Complete

**Input**: Administrator settings MUST record whether the study is **submitted** or **approved** by the research ethics committee, and the committee identity/contact (currently HUAC/UFCG and related data). All invite e-mail templates MUST adapt via placeholders. A **consent official** flag in settings MUST let the researcher leave the provisional TCLE situation and mark the published form as the official one. Version **0.47.0**.

**Depends on**: 006, 031, 033

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Seed e-mails `inicial` / `lembrete` / `agradecimento` | Hard-code “foi **aprovada** pelo CEP do **HUAC/UFCG**” + e-mails/telefone/horário | Status and CEP data not driven by settings |
| Admin **E-mail send settings** | CAAE + URL in API; CAAE/URL **missing from the HTML form** (TS still holds them); dates only in UI | No ethics status, no CEP fields, no official-TCLE switch |
| Invite renderer | `{{nome}}` `{{caae}}` `{{url}}` `{{coleta_inicio}}` `{{coleta_fim}}` | No ethics / TCLE placeholders |
| Consent (participant) | Form text may say provisional; UI has no chrome for provisional vs official | No admin-controlled provisional banner |
| Consent API model | version, language, text, publishedAt | No `provisional` / ethics status for the UI |
| TCLE body in DB | Edited offline (e.g. `prehomolog-1`) | Flag does not rewrite the body; it controls UI + template variables |

## User Scenarios

### US1 - Admin configures ethics status and CEP data (P1)

1. Given an administrator on E-mail send settings, When the form loads, Then they can view and save:
   - CAAE, platform URL (restored on the form if absent),
   - collection / reminder date-times (unchanged),
   - **ethics status**: `submitted` or `approved`,
   - **ethics committee** name (e.g. Comitê de Ética em Pesquisa do HUAC/UFCG),
   - CEP e-mail, optional alternate e-mail, phone, office hours,
   - **consent official** (boolean): off = provisional TCLE; on = official.
2. Given invalid ethics status, When they save, Then the API rejects with a field problem.
3. Given saved values, When templates are rendered, Then the new placeholders reflect those settings.

### US2 - Invite templates use ethics placeholders (P1)

1. Given the three templates, When seeded or updated by migration, Then they use placeholders instead of hard-coded “aprovada” / HUAC contact blocks where applicable.
2. Given status `approved`, When an e-mail is rendered, Then `{{ethics_status_phrase}}` reads as approved-by (pt-BR seed wording).
3. Given status `submitted`, When rendered, Then the phrase reads as submitted-to (pt-BR).
4. Placeholders include at least: `{{ethics_status_phrase}}`, `{{ethics_committee}}`, `{{ethics_email}}`, `{{ethics_email_alt}}`, `{{ethics_phone}}`, `{{ethics_hours}}`, `{{tcle_status}}` (`provisório` / `oficial`), plus existing 031 variables.

### US3 - Provisional vs official TCLE in the participant UI (P1)

1. Given `consentOfficial` is false and a consent form is published, When the participant opens the consent screen, Then a sober provisional notice is shown (role=status).
2. Given the administrator sets `consentOfficial` to true and saves, When the participant opens consent again, Then that provisional notice is absent.
3. The flag does **not** by itself publish or replace the consent form text; the researcher still publishes the version they choose.

## Requirements

- **FR-001**: Flyway adds on `config`: `ethics_status` (`submitted`|`approved`), `ethics_committee`, `ethics_email`, `ethics_email_alt` (nullable), `ethics_phone`, `ethics_hours`, `consent_official` (boolean, default false). Seed current HUAC/UFCG defaults; status default `submitted` for pré-homolog.
- **FR-002**: Extend invite settings API (GET/PUT) and admin UI; restore CAAE + platform URL fields on the form; i18n for new labels.
- **FR-003**: `InviteTemplateRenderer` substitutes the new placeholders; update seeded template bodies (and `backend/.../mail/` copies if present) to use them.
- **FR-004**: Consent current form HAL exposes `provisional` (= !consentOfficial) so the participant UI can show/hide the notice; optional `ethicsStatus` for wording of the translation note when useful.
- **FR-005**: App version **0.47.0**; 1.0 gated; no cloud; clean local staging (DB + app).

## Success Criteria

- **SC-001**: Staging: admin saves `submitted` vs `approved` and CEP fields; Mailpit inicial reflects the phrase and contacts.
- **SC-002**: Staging: with official flag off, consent shows provisional notice; with flag on, notice gone.
- **SC-003**: ROADMAP 047 Complete at 0.47.0; unit/API coverage for renderer and settings round-trip.

## Assumptions

- Invite template bodies remain pt-BR (as today); admin chrome is i18n’d.
- Turning official on does not auto-rename consent form versions or strip provisional wording inside the stored TCLE text.
- “All templates” in scope = the three invite kinds + the consent provisional chrome (not PDF/export of TCLE files outside Veredito).
