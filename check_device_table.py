import sqlite3

conn = sqlite3.connect('management.db')
cursor = conn.execute("PRAGMA table_info(device_info)")
columns = cursor.fetchall()
print('device_info 表结构:')
for col in columns:
    print(f"  {col[1]} ({col[2]})")

conn.close()