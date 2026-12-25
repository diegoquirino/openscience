# Quickstart: 062-review-send-button

Local staging only. Do not deploy. Do not point this stack at production.

## Automated

```powershell
cd frontend
npm test -- --watch=false
npm run i18n:check
```

## Manual

1. Open the local URL reported for this build.
2. Sign in as a fictitious participant, finish onboarding, request a Minitest block.
3. Answer every item with Continue until **Revisão**.
4. Immediately below “Confira suas respostas. Abra um item para alterá-lo e depois envie o bloco.”, find the green send button.
5. Check that the label includes the block size and says the answers only count to finish 1 task of that many classifications after clicking the button.
6. Click the button: the block is submitted. Without that click, answers stay drafts.
