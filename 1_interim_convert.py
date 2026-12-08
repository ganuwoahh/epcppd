import duckdb
from pathlib import Path
import pandas as pd

Path('data/interim').mkdir(parents=True, exist_ok=True)
con = duckdb.connect()

ppd_cols = { #adding field names
    'transaction_id': 'VARCHAR', #{A42E2F04-2538-4A25-94C5-49E29C6C8FA8}
    'price': 'BIGINT', #18500
    'date_of_transfer': 'TIMESTAMP', #31/01/1995  00:00:00
    'postcode': 'VARCHAR', #TQ1 1RY
    'property_type': 'VARCHAR', #F
    'new_build': 'VARCHAR', #N
    'tenure': 'VARCHAR', #L
    'paon': 'VARCHAR', #VILLA PARADISO
    'saon': 'VARCHAR', #FLAT 10
    'street': 'VARCHAR', #HIGHER WARBERRY ROAD
    'locality': 'VARCHAR', #TORQUAY
    'town': 'VARCHAR', #TORQUAY
    'district': 'VARCHAR', #TORBAY
    'county': 'VARCHAR', #TORBAY
    'ppd_category': 'VARCHAR', #A
    'record_status': 'VARCHAR', #A
}

#make ppd into a parquet
'''
con.execute(f"""
    COPY (
        SELECT * FROM read_csv('data/raw/ppd_raw.csv', header = false, columns = {ppd_cols})
    ) TO 'data/interim/ppd.parquet' (FORMAT PARQUET)
""")
'''

#make epc into a parquet. only the certificates from the raw. all varchar and ignore errors to avoid errors. adding last field as filename because it's year information
'''
con.execute(f"""
    COPY (
        SELECT * FROM read_csv('data/raw/epc_certs_raw/*certificates*.csv', header = true, all_varchar = true, ignore_errors = true, union_by_name = true, filename = true)
    ) TO 'data/interim/epc.parquet' (FORMAT PARQUET)
""")
'''

print('number of certificates per year: ')
print(con.sql("""
    SELECT filename, count(*) AS n FROM 'data/interim/epc.parquet' GROUP BY 1 ORDER BY 1
""").show(max_width=250, max_rows=100))

print("EPC rows:")
con.sql("SELECT count(*) AS n FROM 'data/interim/epc.parquet'").show()

print("PPD rows:")
con.sql("SELECT count(*) AS n FROM 'data/interim/ppd.parquet'").show()

print('done')