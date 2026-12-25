# Feature Specification: Review send button under the confirmation message

**Feature Branch**: `cursor/confirmation-save-float-45a3` (Spec Kit **062**)

**Created**: 2026-12-24

**Status**: Complete

**Input**: On the review screen, immediately below the message that asks the rater to check the answers and submit the block, place a highlighted green send button. Strengthen the button label so it says that the entered answers only count to finish 1 task of X classifications if the rater confirms the send by clicking that button. X is the task's classification count (block size). Keep the three UI languages consistent. Keep other evaluation rules unchanged. Version **1.2.0**. Local staging only; no production deploy.

**Depends on**: 007, 061

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Review intro | Asks the rater to check answers and then submit the block | The send action sits after the item list, with a short label |
| Send action | Short label; primary fill of the theme | Must sit immediately below the intro, in a highlighted green, with a stronger label |
| Label meaning | “Submit block” | Must say that entered answers only count to finish 1 task of X classifications after clicking this button |
| Languages | pt-BR, en-US, es-ES | The new label must exist in the three locales |
| Study rules | Drafts until Submit; Submit finalizes; cancel discards; incomplete block refused | Unchanged |

## User Scenarios

### US1 - Send action sits under the review message (P1)

On the review screen, the rater reads the instruction to check the answers. Immediately below that message, a highlighted green send button is shown, before the list of items.

**Why this priority**: The rater asked to see the send action right after the review message, not only after scrolling the list.

**Independent Test**: Open review after answering a block; the green send button is the next control after the intro message.

**Acceptance Scenarios**:

1. **Given** the rater reached review, **When** the intro message is shown, **Then** a highlighted green send button appears immediately below that message.
2. **Given** review with every item answered, **When** the rater clicks that button, **Then** the block is submitted with the same rule as Submit today.
3. **Given** review with a pending item, **When** the screen is shown, **Then** the green send button is still immediately below the intro and stays disabled; the existing incomplete hint and the link to the first pending item remain.
4. **Given** a phone-width screen, **When** the long label is shown, **Then** the button wraps and stays usable.

### US2 - Label states when answers count (P1)

The send button label says that the entered answers only count to finish 1 task of X classifications if the rater confirms the send by clicking that button. X is the number of classifications in the held task.

**Why this priority**: Without this reinforcement, drafts saved on confirmation can look already final.

**Independent Test**: Open review of a task with size X; the button label includes X and the confirmation wording in the current UI language.

**Acceptance Scenarios**:

1. **Given** a held task of size X, **When** review is shown, **Then** the send label includes X.
2. **Given** pt-BR, **When** review is shown, **Then** the label states that the inserted answers only count for real to finish 1 task of X classifications if the send is confirmed by clicking that button.
3. **Given** en-US or es-ES, **When** review is shown, **Then** the same meaning appears in that language.
4. **Given** the rater has not clicked the send button, **When** review is still open, **Then** the answers remain drafts, as in specs 007 and 061.

### US3 - Other evaluation rules stay the same (P1)

**Acceptance Scenarios**:

1. Reaching review still persists complete answers as drafts (spec 061).
2. Submit still makes every response of the block final at once.
3. Cancel, allowed pairs, countdown, reservation expiry and one block per system are unchanged.
4. Incomplete blocks are still refused.

### Edge Cases

- Incomplete block: the send button stays immediately below the intro and disabled; the rater is still pointed to the first pending item.
- Reservation expired: the send button stays disabled; Try again still appears.
- Last block smaller than the default size: X is that task's size, not the default block size.
- Long label on a narrow screen: the button wraps and remains clickable.

## Requirements

- **FR-001**: On the review screen, a highlighted green send button MUST appear immediately below the review intro message.
- **FR-002**: The send button label MUST state that the entered answers only count to finish 1 task of X classifications if the rater confirms the send by clicking that button, where X is the held task's classification count.
- **FR-003**: The send label MUST exist in pt-BR, en-US and es-ES, with the same meaning.
- **FR-004**: Clicking the enabled send button MUST submit the block with the existing Submit rule. The button MUST stay disabled while the block is incomplete, while submitting, or after the reservation expired.
- **FR-005**: Other evaluation rules (drafts until Submit, cancel, pairs, reservation, queue, confirmation persist, floating item actions) MUST stay as they are.
- **FR-006**: App version **1.2.0** (`1.2.0+dev` locally). No production deploy, no production database change, no change to the published consent form.

## Success Criteria

- **SC-001**: After the review intro, the next control is the highlighted green send button.
- **SC-002**: The send label includes the task size and the confirmation wording, in the three UI languages.
- **SC-003**: Clicking the enabled button still finishes the block; drafts still do not count before that click.
- **SC-004**: ROADMAP 062 Complete at 1.2.0; clean local staging is available for manual test.

## Assumptions

- The review screen (`/label/review`, pt-BR **Revisão**) is the confirmation screen of the edits.
- X is the held task size (items / classifications in the block), including a last block that may be smaller than the default size.
- One send button on review is enough: the action moves under the intro. The incomplete hint and the first-pending link stay after the item list.
- Green highlight uses a filled Material button restyled green, readable on the light theme.
- Persistence and Submit stay as in specs 007 and 061. No schema change.
