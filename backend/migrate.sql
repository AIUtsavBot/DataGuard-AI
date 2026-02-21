
ALTER TABLE validation_runs ADD COLUMN is_baseline BOOLEAN DEFAULT FALSE;
ALTER TABLE validation_runs ADD COLUMN schema_signature VARCHAR(500);
