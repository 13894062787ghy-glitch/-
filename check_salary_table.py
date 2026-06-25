import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

# 获取salary_info表的列
cur.execute("PRAGMA table_info(salary_info)")
columns = cur.fetchall()
print("salary_info表结构:")
for col in columns:
    print(f"  {col[1]} ({col[2]})")

print(f"\n总列数: {len(columns)}")

conn.close()
