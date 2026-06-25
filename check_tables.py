import sqlite3

conn = sqlite3.connect('management.db')
cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in cursor.fetchall()]
print('存在的表:', tables)
conn.close()