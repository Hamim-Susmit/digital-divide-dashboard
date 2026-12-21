-- Run from the project root in a new database with PostGIS available.
\set ON_ERROR_STOP on
BEGIN;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA IF NOT EXISTS broadband;
SET LOCAL search_path = broadband, public;
CREATE TEMP TABLE shapes (fips text PRIMARY KEY, polygon jsonb);
\copy shapes FROM 'boundaries.csv' CSV
CREATE TABLE county (
    fips text PRIMARY KEY CHECK (fips ~ '^[0-9]{5}$'),
    geom geometry(MultiPolygon,4326) NOT NULL CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
INSERT INTO county
SELECT fips, ST_Multi(ST_CollectionExtract(ST_MakeValid(ST_GeomFromGeoJSON(polygon)),3)) FROM shapes;
CREATE INDEX county_geom ON county USING gist(geom);
ANALYZE county;
CREATE TABLE subscriptions (
    fips text REFERENCES county, households integer NOT NULL CHECK (households > 0),
    hh_moe integer, subscribers integer NOT NULL CHECK (subscribers BETWEEN 0 AND households),
    bb_moe integer, no_internet integer, cell_only integer, year smallint,
    PRIMARY KEY(fips,year)
);
\copy subscriptions FROM 'site/atlas/data/survey.csv' CSV HEADER
CREATE MATERIALIZED VIEW adjacent AS
SELECT c.fips, other.fips AS neighbor
FROM county c JOIN county other ON c.fips <> other.fips AND ST_Touches(c.geom,other.geom);
CREATE UNIQUE INDEX directed_edge ON adjacent(fips,neighbor);
CREATE TEMP TABLE expected_edges(a text,b text,PRIMARY KEY(a,b),CHECK(a<b));
\copy expected_edges FROM 'site/atlas/data/neighbors.csv' CSV HEADER
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM (SELECT fips,neighbor FROM adjacent WHERE fips < neighbor) AS edges
        FULL OUTER JOIN expected_edges e ON e.a=edges.fips AND e.b=edges.neighbor
        WHERE e.a IS NULL OR edges.fips IS NULL
    ) THEN RAISE EXCEPTION 'Python and PostGIS county adjacency disagree';
    END IF;
END $$;
CREATE VIEW trends AS
WITH base AS (
    SELECT *, left(fips,2) AS state_fips, households - subscribers AS gap,
        100.0 * subscribers / households AS rate
    FROM subscriptions
), ranked AS (
    SELECT *, rate - lag(rate) OVER (PARTITION BY fips ORDER BY year) AS change_pp,
        dense_rank() OVER (PARTITION BY state_fips,year ORDER BY gap DESC) AS state_gap_rank,
        100.0 * sum(subscribers) OVER w / sum(households) OVER w AS state_rate
    FROM base WINDOW w AS (PARTITION BY state_fips,year)
)
SELECT *, rate - state_rate AS state_gap_pp FROM ranked;
CREATE VIEW neighborhood AS
SELECT t.fips,t.year,t.rate,count(n.fips) AS neighbors,
    avg(n.rate) AS neighbor_mean,t.rate - avg(n.rate) AS local_gap_pp
FROM trends t LEFT JOIN adjacent a USING(fips)
LEFT JOIN trends n ON n.fips=a.neighbor AND n.year=t.year
GROUP BY t.fips,t.year,t.rate;
CREATE VIEW state_summary AS
SELECT state_fips,year,sum(households) AS households,sum(gap) AS gap,
       round(100.0*sum(subscribers)/sum(households),3) AS weighted_rate,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY rate)::numeric,3) AS median_county_rate
FROM trends GROUP BY state_fips,year;
DO $$
BEGIN
    IF (SELECT count(*) FROM county) <> 3144 OR (SELECT count(*) FROM subscriptions) <> 9432
      OR (SELECT count(*) FROM adjacent) < 12000 OR (SELECT count(*) FROM state_summary) <> 153
      OR (SELECT count(*) FROM neighborhood) <> 9432
      OR (SELECT sum(gap) FROM state_summary WHERE year=2024) <> 11654423
    THEN RAISE EXCEPTION 'County layer or household reconciliation failed';
    END IF;
END $$;
COMMIT;
SELECT year,sum(gap) AS households_without_broadband FROM broadband.state_summary GROUP BY year ORDER BY year;
