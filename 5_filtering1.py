import duckdb
con = duckdb.connect()

con.execute("""
    CREATE VIEW p AS
    SELECT * FROM 'data/interim/ppd_selected.parquet'
    WHERE date_of_transfer >= '2008-10-01'
      AND ppd_category = 'A'
      AND property_type <> 'O'
      AND postcode IS NOT NULL
""")

print("rows after non-price filters:")
con.sql("SELECT count(*) AS n FROM p").show()

print("price quantiles:")
con.sql("""
    SELECT quantile_cont(price, [0.001, 0.005, 0.01, 0.05, 0.5, 0.95, 0.99, 0.995, 0.999, 0.99995]) AS q
    FROM p
""").show(max_width=250)

print("rows removed by candidate thresholds:")
con.sql("""
    SELECT count(*) FILTER (WHERE price < 10000)    AS lt_10k,
           count(*) FILTER (WHERE price < 20000)    AS lt_20k,
           count(*) FILTER (WHERE price < 50000)    AS lt_50k,
           count(*) FILTER (WHERE price > 5000000)  AS gt_5m,
           count(*) FILTER (WHERE price > 10000000) AS gt_10m,
           count(*) FILTER (WHERE price > 20000000) AS gt_20m
    FROM p
""").show(max_width=250)

print("log10(price) histogram (bins of 0.25):")
con.sql("""
    SELECT round(floor(log10(price) * 4) / 4, 2) AS log10_bin, count(*) AS n
    FROM p GROUP BY 1 ORDER BY 1
""").show(max_rows=40)

print("median price by year:")
con.sql("""
    SELECT year(date_of_transfer) AS yr, quantile_cont(price, 0.5) AS median_price, count(*) AS n
    FROM p GROUP BY 1 ORDER BY 1
""").show(max_rows=30)