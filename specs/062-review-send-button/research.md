# Research: 062-review-send-button

## Decision: One send button, immediately below the intro

**Decision**: Move the existing Submit control to sit right after the review intro. Do not keep a second Submit after the item list.

**Rationale**: The request asks for the send button immediately below that message. Two send buttons would split the confirmation action.

**Alternatives considered**: Duplicate the button at top and bottom. Rejected as extra UI for the same action.

## Decision: Label carries the confirmation warning

**Decision**: Put the reinforcement in the button label, with X = held task size.

**Rationale**: The request asks for the reinforcement on the button label. Task size is the classification count of that block, including a shorter last block.

**Alternatives considered**: A helper sentence next to a short button. Rejected because the label itself must carry the warning.

## Decision: Green filled Material button

**Decision**: Keep `mat-flat-button` and restyle `.submit.send-confirm` with a green fill and white text, wrapping the long label.

**Rationale**: Constitution requires Angular Material. The theme primary is azure, so a dedicated green fill is needed for “highlighted in green”. The app uses a light color scheme.

**Alternatives considered**: Theme primary only. Rejected because it would not read as green.

## Decision: Version 1.2.0

**Decision**: Bump the product line from **1.1.0** to **1.2.0**.

**Rationale**: ROADMAP: after 1.0.0, later features use `1.x.y`. This is a user-visible labeling-flow change.
