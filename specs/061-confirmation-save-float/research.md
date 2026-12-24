# Research: 061-confirmation-save-float

## Decision: Confirmation is the existing review screen

**Decision**: Treat `/label/review` (pt-BR **Revisão**) as the confirmation screen of the edits.

**Rationale**: After the last item, the rater checks answers, may edit, then submits. That is the confirmation step named in the request.

**Alternatives considered**: A new screen; auto-submit on arrival. Auto-submit would change the rule that labels count only after Submit.

## Decision: Persist drafts, do not finalize

**Decision**: Reaching confirmation stores drafts. Submit still finalizes.

**Rationale**: FR-003 and spec 007 keep drafts until Submit. Reloading confirmation already shows server drafts; the gap is an item edited (or completed) and left without Continue.

**Alternatives considered**: Finalize on confirmation. Rejected so other evaluation rules stay unchanged.

## Decision: Save a complete item when leaving the item screen

**Decision**: If impact and operation form an allowed pair, save the draft when the rater leaves the item (Back, confirmation, another item). Incomplete answers stay unsaved, as today.

**Rationale**: Browser Back from an edit opened on confirmation currently drops the change. Saving on leave closes that gap without a new API.

**Alternatives considered**: Save only when the next URL is review. Broader leave-save also keeps Back from losing a finished item.

## Decision: Sticky bottom bar on item screens

**Decision**: `position: sticky; bottom: 0` for Back / Continue / Cancel, with padding so the last question can scroll above the bar.

**Rationale**: Sticky stays in the item layout and remains visible while scrolling. Fixed would also work; sticky is enough for “float at the bottom”.

**Alternatives considered**: Keep the Actions accordion panel. Rejected because the panel sits at the end of a long page.

## Decision: Version 1.1.0

**Decision**: Bump the product line from **1.0.0** to **1.1.0**.

**Rationale**: ROADMAP: after 1.0.0, later features use `1.x.y`.
