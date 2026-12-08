import duckdb
con = duckdb.connect()
con.execute("CREATE VIEW epc AS SELECT * FROM 'data/interim/epc_filtered.parquet'")
con.execute("CREATE VIEW ppd AS SELECT * FROM 'data/interim/ppd_filtered.parquet'")

def show(title, sql, rows=40):
    print(f"\n=== {title} ===")
    con.sql(sql).show(max_width=250, max_rows=rows)

# Age band: every value beyond the top 40 we already saw (long output, expected)
show("age band tail", """
    SELECT construction_age_band, count(*) AS n FROM epc
    GROUP BY 1 ORDER BY 2 DESC LIMIT 1000 OFFSET 40""", 400)

show("score range per band", """
    SELECT current_energy_rating AS band, count(*) AS n,
           min(TRY_CAST(current_energy_efficiency AS INT)) AS lo,
           quantile_cont(TRY_CAST(current_energy_efficiency AS INT), 0.01) AS p01,
           quantile_cont(TRY_CAST(current_energy_efficiency AS INT), 0.99) AS p99,
           max(TRY_CAST(current_energy_efficiency AS INT)) AS hi,
           count(*) FILTER (WHERE TRY_CAST(current_energy_efficiency AS INT) > 100) AS over_100
    FROM epc GROUP BY 1 ORDER BY 1""")

show("most repeated UPRNs", """
    SELECT uprn, count(*) AS n FROM epc
    WHERE uprn IS NOT NULL GROUP BY 1 ORDER BY 2 DESC LIMIT 15""", 15)

show("UPRN length", """
    SELECT length(uprn) AS len, count(*) AS n FROM epc
    WHERE uprn IS NOT NULL GROUP BY 1 ORDER BY 1""")

show("date format check", """
    SELECT
      count(*) FILTER (WHERE NOT regexp_matches(lodgement_date, '^[0-9]{4}-[0-9]{2}-[0-9]{2}$')) AS bad_lodgement,
      count(*) FILTER (WHERE NOT regexp_matches(inspection_date, '^[0-9]{4}-[0-9]{2}-[0-9]{2}$')) AS bad_inspection,
      count(*) FILTER (WHERE TRY_CAST(inspection_date AS DATE) > TRY_CAST(lodgement_date AS DATE)) AS inspected_after_lodged
    FROM epc""")

show("EPC address samples", """
    SELECT address, address1, address2, address3, postcode, posttown
    FROM epc USING SAMPLE 15""", 15)

show("PPD flat samples", """
    SELECT * FROM (SELECT paon, saon, street, locality, town, postcode
                   FROM ppd WHERE property_type = 'F') USING SAMPLE 15""", 15)

show("PPD flats with NO saon", """
    SELECT * FROM (SELECT paon, saon, street, postcode
                   FROM ppd WHERE property_type = 'F' AND saon IS NULL) USING SAMPLE 15""", 15)

show("EPC local authorities", """
    SELECT DISTINCT local_authority, local_authority_label FROM epc ORDER BY 2 LIMIT 15""", 15)

show("PPD districts", "SELECT DISTINCT district FROM ppd ORDER BY 1 LIMIT 15", 15)