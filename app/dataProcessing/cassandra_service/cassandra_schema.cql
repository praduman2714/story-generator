-- 1️⃣ Create keyspace
CREATE KEYSPACE IF NOT EXISTS bio_medical_story
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

-- 2️⃣ Switch to keyspace
USE bio_medical_story;

-- 3️⃣ Create table
CREATE TABLE IF NOT EXISTS biomed_data (
    source text,
    subtype text,
    topic text,
    external_id text,
    title text,
    summary text,
    published_at timestamp,
    country text,
    organizations list<text>,
    url text,
    raw text,
    PRIMARY KEY ((topic), source, external_id)
);
