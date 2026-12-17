# Feature Specification: Official consent flag strips draft marks from TCLE text

**Feature Branch**: `048-consent-official-draft-marks`

**Created**: 2026-12-17

**Status**: Complete

**Input**: When the administrator marks the consent form as **official** in e-mail send settings (`consentOfficial`), the participant (and reference) TCLE text MUST no longer show fixture/draft watermarks such as “FIXTURE / RASCUNHO DEV”, “NÃO APROVADO PELO CEP”, or the internal “Marcação interna: rascunho…” footer. The setting alone is enough; the researcher MUST NOT have to re-publish a new form body only to clear those marks. Version **0.48.0**.

**Depends on**: 047

## Mapping (inventory)

| Surface | Today (047) | Gap |
|---|---|---|
| Fixture `consent_form_text` (staging/tests) | Hard-coded draft title, disclaimer and internal mark | Marks stay in the stored body forever |
| Consent API `text` | Raw DB text; `provisional` only drives UI chrome | Official flag does not change `text` |
| Admin hint | Says official does not change published text | Contradicts the researcher’s expectation |
| Production published TCLE | May still carry draft phrases if copied from fixture | Same gap if marks remain in the body |

## User Scenarios

### US1 - Official flag clears draft marks on read (P1)

1. Given a published consent form whose body still contains known draft watermarks, and `consentOfficial` is false, When a participant opens consent, Then the text still includes those watermarks (and the provisional UI notice from 047).
2. Given the administrator sets `consentOfficial` to true and saves, When the participant opens consent again (any locale), Then the served `text` no longer contains the known draft watermarks (title suffixes, draft disclaimers, internal CEP mark), and the provisional UI notice remains absent.
3. Given `consentOfficial` is true, When the reference pt-BR text is loaded via `vd:consent-text`, Then the same stripping applies.
4. Given `consentOfficial` is turned back to false, When consent is loaded again, Then the stored watermarks reappear (stripping is presentation-only; the database body is unchanged).

### US2 - Admin copy matches behaviour (P2)

1. Given the e-mail send settings screen, When the official checkbox hint is shown, Then it states that turning official on also hides known draft watermarks in the consent text shown to participants.

## Requirements

- **FR-001**: While serving consent text (`ConsentService`), if `consentOfficial` is true, apply a deterministic draft-mark stripper to the body before returning it; if false, return the stored body unchanged.
- **FR-002**: The stripper MUST remove at least: fixture/dev title suffixes (pt-BR, en-US, es-ES), known draft disclaimer paragraphs/sentences in those languages, and the pt-BR “Marcação interna: rascunho…” footer; then normalize excess blank lines.
- **FR-003**: Stripping MUST NOT persist to `consent_form_text` (no UPDATE of the published body solely from the flag).
- **FR-004**: Update the admin official-flag hint (i18n) to match FR-001.
- **FR-005**: App version **0.48.0**; 1.0 gated; no cloud; clean local staging (DB + app).

## Success Criteria

- **SC-001**: Staging: with official off, pt-BR consent still shows “NÃO APROVADO PELO CEP” / “Marcação interna”; with official on, those strings are gone from the on-screen text.
- **SC-002**: Automated test: round-trip official on → consent `text` has no FIXTURE / NÃO APROVADO / Marcação interna; official off → they return.
- **SC-003**: ROADMAP 048 Complete at 0.48.0.

## Assumptions

- Known draft marks are the fixture phrases (and the same strings if left in a published body). Arbitrary free-text edits outside that set are not auto-rewritten.
- The provisional chrome from 047 remains; this spec only fixes the body `text` gap.
