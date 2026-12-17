# Feature Specification: Toggle to mark TCLE as official

**Feature Branch**: `050-tcle-official-toggle`

**Created**: 2026-12-17

**Status**: Complete

**Input**: On E-mail send settings, the control that marks the consent form as official MUST be a **Material slide toggle** (not a plain checkbox), so the administrator can switch provisional ↔ official clearly. Behaviour of `consentOfficial` (047/048) is unchanged. Version **0.50.0**.

**Depends on**: 047, 048

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Admin e-mail settings | Native `<input type="checkbox">` for `consentOfficial` | Not a toggle button / slide toggle |
| API / stripper / provisional notice | Already driven by `consentOfficial` | No change |

## User Scenarios

### US1 - Official TCLE slide toggle (P1)

1. Given an administrator on E-mail send settings, When the form loads, Then `consentOfficial` is shown as a Material slide toggle with an accessible label.
2. Given the toggle is off (provisional), When they turn it on and save, Then settings persist `consentOfficial=true` (same API as today).
3. Given the toggle is on, When they turn it off and save, Then settings persist `consentOfficial=false`.

## Requirements

- **FR-001**: Replace the checkbox with `mat-slide-toggle` bound to `consentOfficial`; keep `data-testid="email-settings-consent-official"`.
- **FR-002**: No API, schema, or consent-text behaviour change beyond the control widget.
- **FR-003**: App version **0.50.0**; 1.0 gated; no cloud; clean local staging.

## Success Criteria

- **SC-001**: Staging: toggle visible; save on/off round-trips; consent provisional chrome follows 047/048.
- **SC-002**: ROADMAP 050 Complete at 0.50.0.
