-- Match each scored bank to its 31 March 2023 report and give it one status.
-- Statuses follow the order fixed in docs/analysis_plan.md: the first match wins.

CREATE TABLE march AS
SELECT unnest(bank.data)
FROM (SELECT unnest(data) AS bank FROM read_json('data/raw/fdic_20230331.json'));

CREATE TABLE failures AS
SELECT unnest(bank.data)
FROM (SELECT unnest(data) AS bank FROM read_json('data/raw/failures_2023q1.json'));

CREATE TABLE events AS
SELECT unnest(event.data)
FROM (SELECT unnest(data) AS event FROM read_json('data/raw/events_2023q1.json'));

-- Every bank named in a merger, acquisition or branch sale, in any role.
CREATE TABLE deals AS
WITH parties AS (
    SELECT CHANGECODE, CHANGECODE_DESC, unnest([CERT, ACQ_CERT, OUT_CERT, SUR_CERT]) AS CERT
    FROM events
    WHERE CHANGECODE IN (216, 221, 223, 224, 810, 811, 712, 722)
)
SELECT CERT, string_agg(DISTINCT CHANGECODE_DESC, '; ' ORDER BY CHANGECODE_DESC) AS deal
FROM parties
WHERE CERT IS NOT NULL
GROUP BY CERT;

CREATE TABLE outcomes AS
SELECT
    banks.*,
    scores.score,
    march.DEPDOM AS DEPDOM_MAR23,
    100.0 * (march.DEPDOM - banks.DEPDOM) / banks.DEPDOM AS deposit_change_pct,
    CASE
        WHEN failures.CERT IS NOT NULL AND march.CERT IS NULL THEN 'failed'
        WHEN deals.CERT IS NOT NULL THEN 'deal'
        WHEN march.CERT IS NULL THEN 'no March report'
        ELSE 'main'
    END AS status,
    deals.deal
FROM 'data/clean/banks_2022.csv' AS banks
JOIN 'outputs/scores_2022.csv' AS scores USING (CERT)
LEFT JOIN march USING (CERT)
LEFT JOIN failures USING (CERT)
LEFT JOIN deals USING (CERT)
ORDER BY CERT;
