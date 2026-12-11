import sys

import duckdb

sql = open(sys.argv[1], encoding="utf-8").read()
con = duckdb.connect("data/warehouse.duckdb", read_only=True)
result = con.sql(sql)

print(result.columns)
for row in result.fetchall():
    print(row)