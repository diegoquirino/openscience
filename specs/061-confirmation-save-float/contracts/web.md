# Web contract: 061-confirmation-save-float

No new endpoint. The client still uses `vd:save-response` (`PUT` of the item draft) and `vd:submit`.

## Item screen

- Route: `/label/items/:position`
- Floating bar: Back (position > 1), Continue, Cancel
- Leaving with a complete allowed pair saves the draft before the next screen

## Confirmation screen

- Route: `/label/review`
- On enter: persist complete unsaved answers of the held task, then show server drafts
- Submit: unchanged (`POST` of `vd:submit`)
- Incomplete block: Submit stays disabled; first pending item still offered
