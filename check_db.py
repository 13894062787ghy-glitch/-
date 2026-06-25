import sqlite3

conn = sqlite3.connect('company_management.db')
cur = conn.cursor()

# 获取所有表
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()
print("数据库中的表:")
for table in tables:
    print(f"  - {table[0]}")

conn.close()
