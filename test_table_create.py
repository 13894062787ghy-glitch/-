import sqlite3

# 直接创建表测试
conn = sqlite3.connect('test_company.db')
cur = conn.cursor()

# 测试创建一个简单的表
cur.execute('''CREATE TABLE IF NOT EXISTS test_table (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)''')

conn.commit()

# 检查表是否创建成功
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cur.fetchall()
print("测试数据库中的表:")
for table in tables:
    print(f"  - {table[0]}")

conn.close()
