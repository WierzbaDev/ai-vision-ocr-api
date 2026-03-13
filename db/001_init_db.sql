CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE jobs (
    job_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

    status TEXT NOT NULL,

    image_path TEXT NOT NULL,

    ocr_text TEXT,
    result TEXT,
    error TEXT,

    sent_to_watch BOOLEAN NOT NULL DEFAULT false,

    created_at TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_jobs_ready
ON jobs (status, sent_to_watch);