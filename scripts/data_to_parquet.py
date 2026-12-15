import duckdb

duckdb.execute("""
    COPY (SELECT * FROM read_csv_auto('data/raw/itineraries.csv'))
    TO 'data/itineraries.parquet' (FORMAT parquet)
""")

print(duckdb.sql("SELECT count(*), min(searchDate), max(searchDate) FROM 'data/itineraries.parquet'"))