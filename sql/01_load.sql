-- Read the raw FDIC download: one row per institution, amounts in $ thousands.
-- The second table, ffiec (RSSDID, last_updated), is loaded by src/clean.py
-- because DuckDB cannot read inside the FFIEC zip file.

CREATE TABLE fdic AS
SELECT unnest(bank.data)  -- one column per field
FROM (
    SELECT unnest(data) AS bank
    FROM read_json('data/raw/fdic_20221231.json')
);
