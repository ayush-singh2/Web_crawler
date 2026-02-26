-- ==========================================
-- LEGAL DATA ENGINE - DATABASE SCHEMA
-- PostgreSQL Only
-- ==========================================

-- =========================
-- COUNTRIES
-- =========================
CREATE TABLE countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    iso_code VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- JURISDICTIONS
-- =========================
CREATE TABLE jurisdictions (
    id SERIAL PRIMARY KEY,
    country_id INTEGER NOT NULL REFERENCES countries(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    level VARCHAR(50), -- federal, state, local
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_jurisdictions_country ON jurisdictions(country_id);

-- =========================
-- AUTHORITIES
-- =========================
CREATE TABLE authorities (
    id SERIAL PRIMARY KEY,
    jurisdiction_id INTEGER NOT NULL REFERENCES jurisdictions(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    source_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_authorities_jurisdiction ON authorities(jurisdiction_id);

-- =========================
-- DOCUMENTS (Stable Identity)
-- =========================
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    authority_id INTEGER NOT NULL REFERENCES authorities(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    document_type VARCHAR(100), -- act, regulation, ordinance
    enacted_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documents_authority ON documents(authority_id);

-- =========================
-- DOCUMENT VERSIONS
-- =========================
CREATE TABLE document_versions (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    content_hash TEXT NOT NULL,
    effective_from DATE,
    effective_to DATE,
    change_ratio FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(document_id, version_number)
);

CREATE INDEX idx_doc_versions_document ON document_versions(document_id);
CREATE INDEX idx_doc_versions_effective ON document_versions(effective_from, effective_to);

-- =========================
-- SECTIONS (Stable Section Identity)
-- =========================
CREATE TABLE sections (
    id SERIAL PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    section_id_raw VARCHAR(100),          -- exact extracted ID (e.g., "1A", "IV", "04")
    display_label TEXT,                   -- full heading text
    section_path INTEGER[] NOT NULL,      -- hierarchical numeric path (e.g., {1,2,3})
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_sections_document ON sections(document_id);
CREATE INDEX idx_sections_path ON sections USING GIN(section_path);

-- =========================
-- SECTION VERSIONS
-- =========================
CREATE TABLE section_versions (
    id SERIAL PRIMARY KEY,
    section_id INTEGER NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
    document_version_id INTEGER NOT NULL REFERENCES document_versions(id) ON DELETE CASCADE,
    title TEXT,
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    effective_from DATE,
    effective_to DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(section_id, document_version_id)
);

CREATE INDEX idx_section_versions_section ON section_versions(section_id);
CREATE INDEX idx_section_versions_doc_version ON section_versions(document_version_id);

-- =========================
-- CRAWL LOGS
-- =========================
CREATE TABLE crawl_logs (
    id SERIAL PRIMARY KEY,
    authority_id INTEGER REFERENCES authorities(id) ON DELETE SET NULL,
    crawl_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pages_crawled INTEGER,
    status VARCHAR(50), -- success, failed
    error_message TEXT
);

CREATE INDEX idx_crawl_logs_authority ON crawl_logs(authority_id);

