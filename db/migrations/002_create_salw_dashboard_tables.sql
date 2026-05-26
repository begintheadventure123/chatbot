CREATE TABLE IF NOT EXISTS chatbot_incident_reports_dashboard (
    global_id text PRIMARY KEY,
    report_id text NOT NULL,
    incident_headline text,
    incident_summary text,
    iso varchar(8),
    incident_date timestamp without time zone,
    primary_incident_type text,
    secondary_incident_type text,
    state_diverted text,
    state_diverted_other text,
    groups_involved text[] NOT NULL DEFAULT '{}'::text[],
    location_of_incident_narrative text,
    report_url text,
    risk_level text,
    incident_year integer,
    incident_month integer,
    incident_day integer,
    country text,
    weapons text[] NOT NULL DEFAULT '{}'::text[],
    raw_properties jsonb,
    data_as_of timestamp without time zone
);

CREATE INDEX IF NOT EXISTS idx_chatbot_incident_reports_dashboard_report_id
ON chatbot_incident_reports_dashboard(report_id);

CREATE INDEX IF NOT EXISTS idx_chatbot_incident_reports_dashboard_incident_date
ON chatbot_incident_reports_dashboard(incident_date);

CREATE INDEX IF NOT EXISTS idx_chatbot_incident_reports_dashboard_country
ON chatbot_incident_reports_dashboard(country);

CREATE INDEX IF NOT EXISTS idx_chatbot_incident_reports_dashboard_weapons_gin
ON chatbot_incident_reports_dashboard USING GIN(weapons);

CREATE INDEX IF NOT EXISTS idx_chatbot_incident_reports_dashboard_groups_gin
ON chatbot_incident_reports_dashboard USING GIN(groups_involved);

CREATE TABLE IF NOT EXISTS chatbot_sync_runs (
    id bigserial PRIMARY KEY,
    sync_name text NOT NULL,
    started_at timestamp without time zone NOT NULL,
    finished_at timestamp without time zone NOT NULL,
    success boolean NOT NULL,
    rows_synced integer,
    latest_incident_date timestamp without time zone,
    details jsonb NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_chatbot_sync_runs_sync_name_started_at
ON chatbot_sync_runs(sync_name, started_at DESC);
