import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

# 检查关键旧模块表的结构
tables = ['employees', 'salary_info', 'attendance', 'leave_requests', 'reimbursements', 
          'device_info', 'device_stock', 'device_inout', 'device_purchase',
          'suppliers', 'supplier_products']

for table in tables:
    print(f"\n=== {table} ===")
    cur.execute(f"PRAGMA table_info({table})")
    columns = cur.fetchall()
    for col in columns:
        print(f"  {col[1]} ({col[2]})")

conn.close()
