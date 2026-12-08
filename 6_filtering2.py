import duckdb

con = duckdb.connect()

SRC = "'data/interim/ppd_selected.parquet'"
PC = "^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$"

steps_ppd = [
    ("sale on/after 2008-10-01", "date_of_transfer >= '2008-10-01'"),
    ("category A only",          "ppd_category = 'A'"),
    ("property type not 'O'",    "property_type <> 'O'"),
    ("postcode present",         "postcode IS NOT NULL"),
    ("postcode well-formed",     f"regexp_matches(upper(trim(postcode)), '{PC}')"),
    ("price >= 20,000",          "price >= 20000"),
    ("price <= 20,000,000",      "price <= 20000000"),
]

total = con.sql(f"SELECT count(*) FROM {SRC}").fetchall()[0][0]
print(f"{'step':30}{'rows left':>14}{'dropped':>12}")
print(f"{'start':30}{total:>14,}")

prev, conds = total, []
for name, cond in steps_ppd:
    conds.append(cond)
    n = con.sql(f"SELECT count(*) FROM {SRC} WHERE {' AND '.join(conds)}").fetchall()[0][0]
    print(f"{name:30}{n:>14,}{prev - n:>12,}")
    prev = n

'''
con.execute(f"""
    COPY (SELECT * EXCLUDE (ppd_category) FROM {SRC} WHERE {' AND '.join(conds)})
    TO 'data/interim/ppd_filtered.parquet' (FORMAT PARQUET)
""")
print("saved data/interim/ppd_filtered.parquet")
'''
print('\n')

#same for epc

SRC = "'data/interim/epc_selected.parquet'"
PC = "^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$"

steps_epc = [
    ("not Scottish region code", "region IS DISTINCT FROM 'S99999999'"),
    ("postcode well-formed",     f"regexp_matches(upper(trim(postcode)), '{PC}')"),
    ("not a park home",          "property_type IS DISTINCT FROM 'Park home'"),
]

total = con.sql(f"SELECT count(*) FROM {SRC}").fetchall()[0][0]
print(f"{'step':30}{'rows left':>14}{'dropped':>12}")
print(f"{'start':30}{total:>14,}")

prev, conds = total, []
for name, cond in steps_epc:
    conds.append(cond)
    n = con.sql(f"SELECT count(*) FROM {SRC} WHERE {' AND '.join(conds)}").fetchall()[0][0]
    print(f"{name:30}{n:>14,}{prev - n:>12,}")
    prev = n

'''
con.execute(f"""
    COPY (SELECT * FROM {SRC} WHERE {' AND '.join(conds)})
    TO 'data/interim/epc_filtered.parquet' (FORMAT PARQUET)
""")
'''

print("saved data/interim/epc_filtered.parquet")