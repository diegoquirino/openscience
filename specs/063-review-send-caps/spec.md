# Feature Specification: All-caps review send button label

**Feature Branch**: `cursor/confirmation-save-float-45a3` (Spec Kit **063**)

**Created**: 2026-12-25

**Status**: Complete

**Input**: Replace the review send button label with the all-caps wording “[CLIQUE AQUI!] PARA FINALIZAR ESTE BLOCO DE CLASSIFICAÇÕES!”. Keep the three UI languages consistent. Keep the green button under the review message and the other evaluation rules unchanged. Version **1.2.1**. Local staging only; no production deploy.

**Depends on**: 062

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Review send label | Long sentence about answers counting only after the click, with the task size | Researcher wants the short all-caps call to click here to finish the block |
| Languages | pt-BR, en-US, es-ES | The new label must exist in the three locales, in capitals |
| Button place and colour | Green send button immediately below the review intro | Unchanged |
| Study rules | Drafts until Submit; Submit finalizes | Unchanged |

## User Scenarios

### US1 - Send label is the all-caps click-here call (P1)

On the review screen, the green send button shows the short all-caps label that asks the rater to click there to finish the block of classifications.

**Why this priority**: The previous long label was not accepted.

**Independent Test**: Open review in pt-BR; the send button reads “[CLIQUE AQUI!] PARA FINALIZAR ESTE BLOCO DE CLASSIFICAÇÕES!”.

**Acceptance Scenarios**:

1. **Given** review in pt-BR, **When** the send button is shown, **Then** its label is exactly “[CLIQUE AQUI!] PARA FINALIZAR ESTE BLOCO DE CLASSIFICAÇÕES!”.
2. **Given** review in en-US or es-ES, **When** the send button is shown, **Then** the same meaning appears in capitals in that language.
3. **Given** review, **When** the screen is shown, **Then** the green button is still immediately below the intro message.

### US2 - Other evaluation rules stay the same (P1)

**Acceptance Scenarios**:

1. Clicking the enabled button still submits the block.
2. Incomplete blocks still keep the button disabled.
3. Drafts still do not count until Submit.

## Requirements

- **FR-001**: The review send button label in pt-BR MUST be “[CLIQUE AQUI!] PARA FINALIZAR ESTE BLOCO DE CLASSIFICAÇÕES!”.
- **FR-002**: The same label MUST exist in en-US and es-ES, in capitals, with the same meaning.
- **FR-003**: The green send button MUST stay immediately below the review intro message.
- **FR-004**: Submit, drafts, cancel, pairs, reservation and queue rules MUST stay as they are.
- **FR-005**: App version **1.2.1** (`1.2.1+dev` locally). No production deploy, no production database change, no change to the published consent form.

## Success Criteria

- **SC-001**: In pt-BR review, the send button shows the requested all-caps label.
- **SC-002**: en-US and es-ES show the equivalent all-caps label.
- **SC-003**: ROADMAP 063 Complete at 1.2.1; clean local staging is available for manual test.

## Assumptions

- The review screen is `/label/review` (pt-BR **Revisão**).
- Capitals apply to the whole label, including the bracketed click-here call.
- The previous long label with the task size is replaced; the task size is not repeated on the button.
- Green highlight and placement from spec 062 stay.

### Edge Cases

- Incomplete block: the same all-caps label is shown on the disabled button.
- Narrow screen: the shorter label still wraps if needed.
