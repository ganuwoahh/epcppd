import duckdb

con = duckdb.connect()

KEEP = [
    "certificate_number",
    "address1", "address2", "address3", "address",
    "local_authority", "local_authority_label",
    "postcode", "posttown",
    "uprn", "uprn_source",
    "current_energy_rating", "current_energy_efficiency",
    "built_form", "construction_age_band", "property_type", "total_floor_area",
    "inspection_date", "lodgement_date", "lodgement_datetime",
    "report_type", "transaction_type",
    "region", "country",
    "filename",
]

cols = ", ".join(KEEP)

con.execute(f"""
    COPY (SELECT {cols} FROM 'data/interim/epc.parquet')
    TO 'data/interim/epc_selected.parquet' (FORMAT PARQUET)
""")

print("rows:")
con.sql("SELECT count(*) AS n FROM 'data/interim/epc_selected.parquet'").show()
print("columns kept:", len(KEEP))
con.sql("DESCRIBE SELECT * FROM 'data/interim/epc_selected.parquet'").show(max_rows=40)