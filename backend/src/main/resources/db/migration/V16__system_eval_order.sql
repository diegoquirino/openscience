-- Spec 051: administrator-ordered system priority for next-task selection.
ALTER TABLE config
    ADD COLUMN system_eval_order JSON NULL AFTER consent_official;
