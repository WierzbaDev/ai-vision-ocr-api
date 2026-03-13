CREATE TABLE IF NOT EXISTS app_config (
    key TEXT PRIMARY KEY,
    value INTEGER NOT NULL,

    CONSTRAINT app_config_value_range
        CHECK (value >= 1 AND value <= 10000)
);

INSERT INTO app_config (key, value)
VALUES
    ('ocr_max_output_tokens', 1000),
    ('analyse_max_output_tokens', 1000)
ON CONFLICT (key) DO NOTHING;