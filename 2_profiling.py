import duckdb
con = duckdb.connect()
con.execute("CREATE VIEW epc AS SELECT * FROM 'data/interim/epc.parquet'")
con.execute("CREATE VIEW ppd AS SELECT * FROM 'data/interim/ppd.parquet'")

def show(title, sql, rows=40):
    print(f"\n=== {title} ===")
    con.sql(sql).show(max_width=200, max_rows=rows)

# 1. Cheap profile of everything in PPD, and of the EPC columns we care about
show("PPD summary", "SELECT * EXCLUDE (q25, q50, q75) FROM (SUMMARIZE ppd)", rows=20)
show("EPC summary (key cols)", """SUMMARIZE SELECT postcode, address, uprn, current_energy_rating,
    current_energy_efficiency, potential_energy_efficiency, total_floor_area,
    number_habitable_rooms, property_type, built_form, construction_age_band,
    tenure, lodgement_date, inspection_date FROM epc""", rows=20)

# 2. Categorical value counts: look for variants of the same thing
def freq(table, col, n=40):
    show(f"{table}.{col}", f"SELECT {col}, count(*) AS n FROM {table} GROUP BY 1 ORDER BY 2 DESC LIMIT {n}", n)

for c in ["property_type", "built_form", "construction_age_band", "tenure",
          "report_type", "uprn_source", "country", "region"]:
    freq("epc", c)
for c in ["property_type", "new_build", "tenure", "ppd_category", "record_status"]:
    freq("ppd", c)

# 3. Numeric sanity: EPC
show("floor area / score sanity", """
    SELECT
      count(*) FILTER (WHERE total_floor_area IS NOT NULL AND TRY_CAST(total_floor_area AS DOUBLE) IS NULL) AS area_unparseable,
      min(TRY_CAST(total_floor_area AS DOUBLE)) AS area_min,
      quantile_cont(TRY_CAST(total_floor_area AS DOUBLE), 0.01) AS area_p01,
      quantile_cont(TRY_CAST(total_floor_area AS DOUBLE), 0.50) AS area_median,
      quantile_cont(TRY_CAST(total_floor_area AS DOUBLE), 0.99) AS area_p99,
      max(TRY_CAST(total_floor_area AS DOUBLE)) AS area_max,
      min(TRY_CAST(current_energy_efficiency AS DOUBLE)) AS score_min,
      max(TRY_CAST(current_energy_efficiency AS DOUBLE)) AS score_max
    FROM epc""")

# 4. Numeric sanity: PPD prices
show("price sanity", """
    SELECT min(price) AS min_price,
           quantile_cont(price, 0.01) AS p01, quantile_cont(price, 0.50) AS median,
           quantile_cont(price, 0.99) AS p99, max(price) AS max_price,
           count(*) FILTER (WHERE price < 1000) AS under_1k,
           count(*) FILTER (WHERE price > 20000000) AS over_20m
    FROM ppd""")

# 5. Postcode format validity (after upper-casing and trimming)
pc_re = "^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$"
for t in ["epc", "ppd"]:
    show(f"{t} postcode validity", f"""
        SELECT count(*) FILTER (WHERE postcode IS NOT NULL AND NOT regexp_matches(upper(trim(postcode)), '{pc_re}')) AS bad_format,
               count(*) FILTER (WHERE trim(postcode) = '') AS blank
        FROM {t}""")

# 6. Linkage feasibility: share of 2008+ sales whose postcode appears in the EPC
show("postcode overlap (upper bound on match rate)", """
    WITH e AS (SELECT DISTINCT replace(upper(trim(postcode)), ' ', '') AS pc FROM epc),
         p AS (SELECT replace(upper(trim(postcode)), ' ', '') AS pc FROM ppd
               WHERE date_of_transfer >= '2008-10-01' AND postcode IS NOT NULL)
    SELECT count(*) AS sales, count(e.pc) AS in_epc_postcodes,
           round(100.0 * count(e.pc) / count(*), 2) AS pct
    FROM p LEFT JOIN e ON p.pc = e.pc""")

# 7. How many certificates does a typical property have?
show("certificates per UPRN", """
    SELECT n_certs, count(*) AS n_properties FROM
      (SELECT uprn, count(*) AS n_certs FROM epc WHERE uprn IS NOT NULL GROUP BY uprn)
    GROUP BY 1 ORDER BY 1 LIMIT 15""", 15)


# 8. Why were EPCs done?
con.sql("""
    SELECT transaction_type, count(*) AS n FROM epc
    GROUP BY 1 ORDER BY 2 DESC
""").show(max_rows=30)

# 9. Rating distribution
con.sql("""
    SELECT current_energy_rating, count(*) AS n FROM epc
    GROUP BY 1 ORDER BY 1
""").show()