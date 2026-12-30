-- Decide which banks can be scored.
-- Each institution gets the FIRST rule that removes it, or NULL if it is kept,
-- so no institution is counted twice.

CREATE TABLE labelled AS
SELECT
    fdic.*,
    ffiec.last_updated,
    CASE
        WHEN ASSET < 1000000
            THEN '1. Under $1 billion in assets'
        WHEN INSFDIC <> 1
            THEN '2. Not FDIC-insured'
        WHEN EQ IS NULL
            THEN '3. No equity reported (US branch of a foreign bank)'
        -- The API turns blanks into 0. A zero is believable only when
        -- insured deposits already cover all domestic deposits.
        WHEN DEPUNA IS NULL OR (DEPUNA = 0 AND DEPINS < DEPDOM)
            THEN '4. Uninsured deposits missing'
        WHEN EQ <= 0
            THEN '5. Zero or negative equity'
        WHEN DEPDOM IS NULL OR DEPDOM <= 0 OR SCHA IS NULL OR SCHF IS NULL
            THEN '6. Another score field missing'
    END AS removed_by
FROM fdic
LEFT JOIN ffiec USING (RSSDID);


-- The banks to score, with only the fields the project needs.
CREATE TABLE banks AS
SELECT
    CERT, NAME, CITY, STALP,
    ASSET, DEPDOM, DEPUNA, SCHA, SCHF, EQ,
    last_updated,
    last_updated < TIMESTAMP '2023-03-08' AS updated_before_stress
FROM labelled
WHERE removed_by IS NULL
ORDER BY CERT;


-- How many banks each rule removes, and how many are left after it.
CREATE TABLE cleaning_log AS
WITH rules(rule) AS (
    VALUES
        ('1. Under $1 billion in assets'),
        ('2. Not FDIC-insured'),
        ('3. No equity reported (US branch of a foreign bank)'),
        ('4. Uninsured deposits missing'),
        ('5. Zero or negative equity'),
        ('6. Another score field missing')
)
SELECT
    rule,
    count(CERT) AS removed,
    (SELECT count(*) FROM labelled) - sum(count(CERT)) OVER (ORDER BY rule) AS remaining
FROM rules
LEFT JOIN labelled ON removed_by = rule
GROUP BY rule
ORDER BY rule;


-- Every large insured bank left out, by name, so nothing is dropped silently.
CREATE TABLE excluded AS
SELECT CERT, NAME, STALP, ASSET, DEPDOM, removed_by
FROM labelled
WHERE ASSET >= 1000000 AND INSFDIC = 1 AND removed_by IS NOT NULL
ORDER BY removed_by, CERT;
