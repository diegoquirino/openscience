# Web contract: 062-review-send-button

No new endpoint. Submit still uses `vd:submit`.

## Review screen

- Route: `/label/review`
- After the intro message: one highlighted green send button
- Label: confirmation wording plus the task size
- Enabled only when every item has a draft, the reservation is valid, and Submit is not in flight
- Click: existing Submit (`POST` of `vd:submit`)
- Incomplete block: button disabled; first pending item still offered after the list
