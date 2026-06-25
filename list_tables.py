import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
tables = cur.fetchall()
print('数据库中的所有表：')
for t in tables:
    print(f'  - {t[0]}')

conn.close()
