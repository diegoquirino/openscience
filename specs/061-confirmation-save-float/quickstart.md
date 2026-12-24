# Quickstart: 061-confirmation-save-float

Local staging only. Do not deploy. Do not point this stack at production.

## Automated

```powershell
cd frontend
npm test -- --watch=false
```

## Manual

1. Open the local URL reported for this build.
2. Sign in as a fictitious participant, finish onboarding, request a Minitest block.
3. On the first item, scroll: Back / Continue / Cancel stay at the bottom.
4. Answer every item with Continue until **Revisão** (confirmation).
5. Reload confirmation **without** Submit: the same answers are still listed.
6. Edit one item, change impact or operation, return to confirmation (Continue or browser Back): the new answer is listed.
7. Submit still finishes the block. Cancel still discards it.
