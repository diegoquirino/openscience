-- Spec 058: administrator opens/closes the study for TCLE and labeling (profile stays allowed when closed).
ALTER TABLE config
    ADD COLUMN study_open BOOLEAN NOT NULL DEFAULT FALSE AFTER consent_official;

UPDATE config SET study_open = FALSE WHERE id = 1;
