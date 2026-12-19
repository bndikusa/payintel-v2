import sqlite3
conn = sqlite3.connect("payintel.db")
for row in conn.execute("SELECT * FROM matches"):
    print(row)