# Feature Specification: Official flag also strips pre-homologation TCLE marks

**Feature Branch**: `cursor/official-tcle-prehomolog-marks-a4fd` (Spec Kit **060**)

**Created**: 2026-12-18

**Status**: Complete

**Input**: When the administrator marks the consent form as official, draft warnings such as “Coleta com participantes reais somente após aprovação.” MUST no longer appear. The published pre-homologation TCLE uses PREHOMOLOG watermarks, not only the staging FIXTURE phrases of spec 048. Version **0.60.0**.

**Depends on**: 047, 048, 050

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Consent stripper (048) | Removes FIXTURE / staging-dev-local / “Marcação interna: rascunho…” | Production `prehomolog-1` uses PREHOMOLOG titles, “pré-homologação” disclaimers and “Marcação interna: pré-homologação produção…” |
| Official flag | Hides the provisional UI notice | Body `text` still shows draft CEP warnings |
| Stored body | Unchanged by the flag | Keep presentation-only stripping |

## User Scenarios

### US1 - Official flag clears pre-homologation marks (P1)

1. Given a published consent form whose body still contains PREHOMOLOG / pré-homologação draft marks, and `consentOfficial` is false, When a participant opens consent, Then those marks remain (and the provisional notice stays).
2. Given the administrator sets `consentOfficial` to true, When the participant opens consent again (any locale), Then the served `text` no longer contains PREHOMOLOG draft titles, pré-homologação disclaimers, “NÃO APROVADO PELO CEP”, “Marcação interna”, or “Coleta com participantes reais somente após aprovação.”
3. Given `consentOfficial` is true, When the reference pt-BR text is loaded, Then the same stripping applies.
4. Given `consentOfficial` is turned back to false, When consent is loaded again, Then the stored watermarks reappear.

## Requirements

- **FR-001**: Extend `ConsentDraftMarkStripper` so that, when official, it also removes the known pre-homologation draft marks in pt-BR, en-US and es-ES (title suffixes, disclaimer sentences/paragraphs, and the adapted internal footer).
- **FR-002**: Keep stripping presentation-only; do not UPDATE `consent_form_text` from the flag.
- **FR-003**: Fixture/staging marks of spec 048 remain stripped when official.
- **FR-004**: App version **0.60.0**; 1.0 gated.

## Success Criteria

- **SC-001**: Unit test: official on a prehomolog body removes “Coleta com participantes reais somente após aprovação.” and PREHOMOLOG / NÃO APROVADO marks; official off leaves them.
- **SC-002**: ROADMAP 060 Complete at 0.60.0.

## Assumptions

- Known draft marks include both the staging fixture phrases and the production pre-homologation adaptations of those phrases.
- Ethics status (`submitted` / `approved`) is a separate admin setting and is not changed by this slice.
