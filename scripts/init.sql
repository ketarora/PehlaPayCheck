CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS tax_rules_kb (
    id BIGSERIAL PRIMARY KEY,
    section_reference TEXT NOT NULL,
    source_document TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(1536),
    applicable_fy TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_kb_embedding
    ON tax_rules_kb USING hnsw (embedding vector_cosine_ops);

CREATE TABLE IF NOT EXISTS calculations (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID DEFAULT gen_random_uuid(),
    input_ctc JSONB NOT NULL,
    old_regime_tax NUMERIC(12,2),
    new_regime_tax NUMERIC(12,2),
    recommended_regime TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS explanation_queries (
    id BIGSERIAL PRIMARY KEY,
    calculation_id BIGINT REFERENCES calculations(id),
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    cited_sections TEXT[],
    created_at TIMESTAMPTZ DEFAULT now()
);
