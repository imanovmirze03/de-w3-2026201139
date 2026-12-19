-- Ulduz sxemi: onlayn_kurs domeni (tələbə = person, kurs = item, qeydiyyat = event)
-- Fakt cədvəlinin dənəvərliyi: bir sətir = bir tələbənin bir kursa bir qeydiyyat hadisəsi.
CREATE SEQUENCE seq_branch START 1;
CREATE SEQUENCE seq_item   START 1;
CREATE SEQUENCE seq_person START 1;

CREATE TABLE dim_date (
    date_key    INTEGER  PRIMARY KEY,                         -- YYYYMMDD
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  VARCHAR  NOT NULL,
    day         SMALLINT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),   -- 1 = bazar ertəsi
    is_weekend  BOOLEAN  NOT NULL
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY DEFAULT nextval('seq_branch'),
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_key INTEGER       PRIMARY KEY DEFAULT nextval('seq_item'),
    item_id  INTEGER       NOT NULL UNIQUE,                   -- mənbə sistemin açarı
    title    VARCHAR       NOT NULL,
    category VARCHAR       NOT NULL,
    price    DECIMAL(10,2) NOT NULL CHECK (price > 0)
);

-- SCD tip 2: hər dəyişiklik yeni sətir (versiya) yaradır. Müddət yarımaçıq: [valid_from, valid_to)
CREATE TABLE dim_person (
    person_key INTEGER PRIMARY KEY DEFAULT nextval('seq_person'),
    person_id  INTEGER NOT NULL,                              -- mənbə sistemin açarı (təbii açar)
    name       VARCHAR NOT NULL,
    branch     VARCHAR NOT NULL,
    plan       VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE    NOT NULL,
    valid_to   DATE    NOT NULL,
    is_current BOOLEAN NOT NULL,
    CHECK (valid_from < valid_to),
    UNIQUE (person_id, valid_from)
);

CREATE TABLE fact_event (
    event_id   INTEGER       PRIMARY KEY,                     -- degenerate ölçü: mənbə hadisənin nömrəsi
    date_key   INTEGER       NOT NULL REFERENCES dim_date (date_key),
    person_key INTEGER       NOT NULL REFERENCES dim_person (person_key),
    item_key   INTEGER       NOT NULL REFERENCES dim_item (item_key),
    branch_key INTEGER       NOT NULL REFERENCES dim_branch (branch_key),
    quantity   SMALLINT      NOT NULL CHECK (quantity BETWEEN 1 AND 4),
    revenue    DECIMAL(12,2) NOT NULL CHECK (revenue > 0)     -- quantity * kursun qiyməti
);
