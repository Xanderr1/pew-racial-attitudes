-- Schema for the cleaned ATP Wave 126 analysis data (one row per respondent).
-- Rebuilt from scratch by Notebook 02 each run.

DROP TABLE IF EXISTS responses;

CREATE TABLE responses (
    respondent_id          INTEGER PRIMARY KEY,   -- row index from the cleaned frame
    weight                 REAL NOT NULL,         -- WEIGHT_W126 survey weight (apply to ALL stats)

    -- Demographics (human-readable labels; refusals stored as NULL)
    age_group              TEXT,                  -- 18-29 / 30-49 / 50-64 / 65+
    gender                 TEXT,
    education              TEXT,                  -- College graduate+ / Some College / H.S. or less
    race                   TEXT,                  -- White/Black/Hispanic/Asian non-Hispanic / Other
    income                 TEXT,
    region                 TEXT,                  -- Census region
    community_type         TEXT,                  -- Urban / Suburban / Rural (self-id)
    party_3way             TEXT,                  -- Dem/Lean Dem / Rep/Lean Rep / Independent

    -- Outcomes
    blm_support            TEXT,                  -- Support / Oppose (NULL if refused)
    blm_raw                REAL,                  -- 1=Strongly support .. 4=Strongly oppose
    racial_fairness_index  REAL,                  -- 0-6: # domains where Black treated less fairly

    -- The six "treated less fairly" domains (1=Black less fairly, 2=White less fairly, 3=equal)
    RACESURV28_a           REAL,
    RACESURV28_b           REAL,
    RACESURV28_c           REAL,
    RACESURV28_d           REAL,
    RACESURV28_f           REAL,
    RACESURV28_g           REAL
);

CREATE INDEX idx_responses_race    ON responses (race);
CREATE INDEX idx_responses_party   ON responses (party_3way);
CREATE INDEX idx_responses_blm     ON responses (blm_support);
CREATE INDEX idx_responses_age     ON responses (age_group);
