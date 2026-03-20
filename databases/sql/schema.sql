-- CRM Database Schema — compatible with PostgreSQL (AWS RDS, Azure DB, GCP Cloud SQL)
-- Digital Marketing CRM: Contact management and interaction tracking

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users / Contacts table (core CRM entity)
CREATE TABLE IF NOT EXISTS contacts (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email         VARCHAR(255) UNIQUE NOT NULL,
    first_name    VARCHAR(100) NOT NULL,
    last_name     VARCHAR(100) NOT NULL,
    company       VARCHAR(255),
    phone         VARCHAR(50),
    status        VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'unsubscribed')),
    source        VARCHAR(50),                          -- marketing channel: email, social, paid, organic
    score         INTEGER DEFAULT 0,                    -- lead score
    tags          TEXT[],                               -- marketing tags
    created_at    TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at    TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Campaigns table
CREATE TABLE IF NOT EXISTS campaigns (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name          VARCHAR(255) NOT NULL,
    type          VARCHAR(50) NOT NULL CHECK (type IN ('email', 'sms', 'social', 'paid')),
    status        VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'scheduled', 'active', 'completed', 'paused')),
    budget        NUMERIC(12, 2),
    start_date    DATE,
    end_date      DATE,
    created_at    TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Campaign enrollments (many-to-many: contacts <-> campaigns)
CREATE TABLE IF NOT EXISTS campaign_contacts (
    campaign_id   UUID NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
    contact_id    UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    enrolled_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status        VARCHAR(20) DEFAULT 'enrolled' CHECK (status IN ('enrolled', 'sent', 'opened', 'clicked', 'converted', 'bounced', 'unsubscribed')),
    PRIMARY KEY (campaign_id, contact_id)
);

-- Interaction log (supplement to NoSQL events store)
CREATE TABLE IF NOT EXISTS interactions (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contact_id    UUID NOT NULL REFERENCES contacts(id) ON DELETE CASCADE,
    campaign_id   UUID REFERENCES campaigns(id),
    type          VARCHAR(50) NOT NULL,                 -- email_open, email_click, page_view, form_submit
    metadata      JSONB,
    occurred_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(email);
CREATE INDEX IF NOT EXISTS idx_contacts_status ON contacts(status);
CREATE INDEX IF NOT EXISTS idx_contacts_source ON contacts(source);
CREATE INDEX IF NOT EXISTS idx_interactions_contact ON interactions(contact_id);
CREATE INDEX IF NOT EXISTS idx_interactions_occurred ON interactions(occurred_at);
CREATE INDEX IF NOT EXISTS idx_campaign_contacts_campaign ON campaign_contacts(campaign_id);

-- Updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER contacts_updated_at
    BEFORE UPDATE ON contacts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
