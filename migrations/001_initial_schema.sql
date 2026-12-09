CREATE SCHEMA study_habits;
REVOKE ALL ON SCHEMA study_habits FROM PUBLIC, anon, authenticated;

CREATE TABLE study_habits.researchers (
    id uuid PRIMARY KEY REFERENCES auth.users (id) ON DELETE CASCADE,
    active boolean NOT NULL DEFAULT false
);

CREATE TABLE study_habits.import_previews (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    researcher_id uuid NOT NULL REFERENCES study_habits.researchers (id),
    source_filename text NOT NULL,
    questionnaire_version text NOT NULL,
    validation_summary jsonb NOT NULL,
    accepted_rows jsonb NOT NULL,
    issues jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE study_habits.datasets (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    -- Retain the confirmation key even after an expired preview is removed.
    source_preview_id uuid NOT NULL UNIQUE,
    questionnaire_version text NOT NULL,
    confirmed_at timestamptz NOT NULL DEFAULT now(),
    accepted_count integer NOT NULL CHECK (accepted_count > 0),
    exclusions jsonb NOT NULL DEFAULT '[]',
    exclusion_note text
);

CREATE TABLE study_habits.survey_responses (
    dataset_id uuid NOT NULL REFERENCES study_habits.datasets (id),
    source_row integer NOT NULL CHECK (source_row >= 2),
    response_values jsonb NOT NULL,
    PRIMARY KEY (dataset_id, source_row)
);

CREATE TABLE study_habits.analysis_runs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    dataset_id uuid NOT NULL REFERENCES study_habits.datasets (id),
    creator_id uuid NOT NULL REFERENCES study_habits.researchers (id),
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    status text NOT NULL CHECK (status IN ('running', 'complete', 'failed')),
    settings jsonb NOT NULL,
    library_versions jsonb NOT NULL,
    descriptive_summaries jsonb,
    candidate_metrics jsonb,
    candidate_assignments jsonb,
    sensitivity_results jsonb,
    error_summary text
);

CREATE TABLE study_habits.reports (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_run_id uuid NOT NULL UNIQUE REFERENCES study_habits.analysis_runs (id),
    outcome text NOT NULL,
    selected_k smallint,
    approval_rationale text NOT NULL CHECK (length(btrim(approval_rationale)) > 0),
    approved_by uuid NOT NULL REFERENCES study_habits.researchers (id),
    approved_at timestamptz NOT NULL DEFAULT now(),
    aggregate_payload jsonb NOT NULL,
    CHECK (
        (outcome = 'selected' AND selected_k IS NOT NULL AND selected_k BETWEEN 2 AND 8)
        OR (outcome = 'inconclusive' AND selected_k IS NULL)
    )
);

CREATE TABLE study_habits.published_report (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    current_report_id uuid REFERENCES study_habits.reports (id),
    data_phase text NOT NULL CHECK (data_phase IN ('test', 'research'))
);

INSERT INTO study_habits.published_report (data_phase) VALUES ('test');

ALTER TABLE study_habits.researchers ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.import_previews ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.datasets ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.survey_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.analysis_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE study_habits.published_report ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON ALL TABLES IN SCHEMA study_habits FROM PUBLIC, anon, authenticated;
