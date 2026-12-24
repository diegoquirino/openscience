# Feature Specification: Save on confirmation and floating evaluation actions

**Feature Branch**: `cursor/confirmation-save-float-45a3` (Spec Kit **061**)

**Created**: 2026-12-24

**Status**: Complete

**Input**: Persist the evaluation result when the rater reaches the confirmation screen of the edits, not only at a later final action. On every evaluation page up to that confirmation screen, the final action buttons float at the bottom. Keep the other evaluation rules unchanged. Version **1.1.0**. Local staging only; no production deploy.

**Depends on**: 007, 008, 022, 023, 045

## Mapping (inventory)

| Surface | Today | Gap |
|---|---|---|
| Item screen | Draft saved on Continue; Back leaves unsaved choices on the page | Edits opened from confirmation can be lost if the rater returns without Continue |
| Confirmation (review) | Shows drafts already on the server; Submit is the later final action that makes labels count | Reaching confirmation does not itself persist a complete result that is still only on the item screen |
| Item actions | Back / Continue / Cancel sit in the Actions panel at the end of a long page | Final actions should stay visible at the bottom while the rater reads the edit |
| Study rules | Drafts until Submit; Submit finalizes; cancel discards; incomplete block refused | Unchanged |

## User Scenarios

### US1 - Persist the result when confirmation is reached (P1)

The rater finishes the items of a block and reaches the confirmation screen of the edits. The evaluation result is stored at that moment as drafts. Submit remains the later action that makes the labels final.

**Why this priority**: The result must not depend only on a later Submit click if the rater already reached confirmation.

**Independent Test**: Answer every item, open confirmation, reload confirmation without submitting; the same answers are still shown.

**Acceptance Scenarios**:

1. **Given** every item of the held block has a complete answer, **When** the rater reaches the confirmation screen, **Then** each answer is stored as a draft on the server before confirmation is shown.
2. **Given** confirmation is showing stored drafts, **When** the rater reloads the page or signs in again before the reservation expires, **Then** confirmation still shows the same answers, without requiring Submit.
3. **Given** confirmation, **When** the rater opens an item, changes the answer, and returns to confirmation, **Then** confirmation shows the changed answer, stored as a draft.
4. **Given** confirmation with every item stored, **When** the rater has not submitted, **Then** the responses are still drafts: they do not count as final labels, exports stay empty of those drafts, and Submit is still required to finish the block.
5. **Given** an item without a complete answer, **When** the rater tries to open confirmation, **Then** confirmation is not treated as complete and the existing incomplete-block rule still applies.

### US2 - Final actions stay at the bottom of evaluation pages (P1)

On every evaluation page up to the confirmation screen, Back, Continue and Cancel stay floating at the bottom of the window so the rater does not scroll to the end of a long item to move on.

**Why this priority**: Item pages are long (use cases, test suite, questions). The actions must stay reachable.

**Independent Test**: Open an item, scroll through the edit and the questions; the action buttons remain visible at the bottom.

**Acceptance Scenarios**:

1. **Given** an item screen, **When** the page is shown, **Then** Back (when there is a previous item), Continue and Cancel float at the bottom of the viewport.
2. **Given** a long item, **When** the rater scrolls the edit, the suite and the questions, **Then** those action buttons remain visible at the bottom.
3. **Given** a phone-width screen, **When** the item is shown, **Then** the floating actions wrap and stay usable without covering the questions permanently (the page keeps space so the last question can scroll above the bar).
4. **Given** Continue is disabled until both questions form an allowed pair, **When** the floating bar is shown, **Then** Continue stays disabled under the same rule.

### US3 - Other evaluation rules stay the same (P1)

**Acceptance Scenarios**:

1. Continue still saves the current item and moves to the next pending item, or to confirmation when none is pending.
2. Submit on confirmation still makes every response of the block final at once.
3. Cancel still asks for confirmation, discards drafts of the held block, and frees the task.
4. Allowed impact × operation pairs, countdown, reservation expiry and one block per system are unchanged.

## Requirements

- **FR-001**: When the rater reaches the confirmation screen of the held block, the system MUST persist every complete answer of that block as a draft before confirmation is shown.
- **FR-002**: Returning to confirmation after editing an item MUST persist the latest complete answer of that item as a draft, without requiring Submit.
- **FR-003**: Persistence at confirmation MUST keep responses as drafts. Only Submit MUST make them final. Incomplete blocks MUST still be refused.
- **FR-004**: On every item screen of the held block, Back (when shown), Continue and Cancel MUST float at the bottom of the viewport.
- **FR-005**: The floating bar MUST remain usable on narrow screens and MUST NOT hide the last question after the rater scrolls to the end.
- **FR-006**: Other evaluation rules (drafts, Submit, cancel, pairs, reservation, queue) MUST stay as they are.
- **FR-007**: App version **1.1.0** (`1.1.0+dev` locally). No production deploy, no production database change, no change to the published consent form.

## Success Criteria

- **SC-001**: After answering a block, confirmation shows the stored answers after a reload, before Submit.
- **SC-002**: After editing an item from confirmation and returning, confirmation shows the new answer.
- **SC-003**: On an item screen, the action buttons stay at the bottom while the page is scrolled.
- **SC-004**: ROADMAP 061 Complete at 1.1.0; clean local staging is available for manual test.

## Assumptions

- The confirmation screen of the edits is the existing block review screen (`/label/review`, pt-BR **Revisão**).
- Evaluation pages up to confirmation are the item screens of the held block.
- Submit on confirmation stays in the page flow; this slice does not auto-submit the block.
- Persistence uses the existing draft save. No schema change.
