# Quickstart: 063-review-send-caps

Local staging only. Do not deploy.

## Automated

```powershell
cd frontend
npx ng test --watch=false --include=src/app/label/review/review.component.spec.ts
npm run i18n:check
```

## Manual

1. Open the local URL reported for this build.
2. Reach **Revisão** with a complete block.
3. Check that the green button reads **[CLIQUE AQUI!] PARA FINALIZAR ESTE BLOCO DE CLASSIFICAÇÕES!**
4. Click it to submit the block.
