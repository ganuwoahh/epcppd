import duckdb

con = duckdb.connect()

con.execute("""
    COPY (
        SELECT * EXCLUDE (record_status) FROM 'data/interim/ppd.parquet'
    ) TO 'data/interim/ppd_selected.parquet' (FORMAT PARQUET)
""")

print("rows:")
con.sql("SELECT count(*) AS n FROM 'data/interim/ppd_selected.parquet'").show()
con.sql("DESCRIBE SELECT * FROM 'data/interim/ppd_selected.parquet'").show(max_rows=20)

'''con.sql("""
    SELECT lodgement_date, transaction_type, current_energy_rating,
           current_energy_efficiency AS score, total_floor_area AS m2,
           uprn, certificate_number, address
    FROM 'data/interim/epc_selected.parquet'
    WHERE posttown ILIKE 'kettering'
      AND regexp_matches(lower(address), '(^|[^0-9a-z])28[, ]+braithwaite')
    ORDER BY lodgement_date
""").show(max_width=250, max_rows=50)

con.sql("""
    SELECT date_of_transfer, price, postcode, property_type, new_build, tenure,
           paon, saon, street, town
    FROM 'data/interim/ppd_selected.parquet'
    WHERE street ILIKE 'braithwaite close'
      AND paon = '28'
      AND town ILIKE 'kettering'
      AND date_of_transfer BETWEEN '2004-01-01' AND '2006-12-31'
    ORDER BY date_of_transfer
""").show(max_width=250, max_rows=50)'''