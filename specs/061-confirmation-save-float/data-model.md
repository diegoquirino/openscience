# Data model: 061-confirmation-save-float

No schema change.

## Response (unchanged)

| Field | Rule in this slice |
|---|---|
| draft vs final | Confirmation persist writes **drafts**. Submit still sets final. |
| `change_impact`, `maintenance_operation` | Same allowed pairs as spec 045. |
| `comment` | Optional, max 1000 characters. |
| `language` | UI language at save time, including a save triggered by reaching confirmation. |

## Task (unchanged)

Held task stays `reserved` until Submit or cancel. Confirmation does not complete the task.
