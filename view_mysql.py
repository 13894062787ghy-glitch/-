"""
查看 MySQL 数据库内容
"""
import os
os.environ['DB_TYPE'] = 'mysql'
os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_USER'] = 'root'
os.environ['DB_PASSWORD'] = 'admin123'
os.environ['DB_NAME'] = 'management'

import pymysql

conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='admin123',
    charset='utf8mb4'
)
cur = conn.cursor()

print("=" * 60)
print("  MySQL 数据库概览")
print("=" * 60)
print()

# 显示所有数据库
cur.execute("SHOW DATABASES")
print("【数据库列表】")
for row in cur.fetchall():
    print(f"  - {row[0]}")
print()

# 切换到 management 数据库
cur.execute("USE management")

# 显示所有表
cur.execute("SHOW TABLES")
tables = [row[0] for row in cur.fetchall()]
print(f"【表列表】 共 {len(tables)} 张表")
for table in tables:
    cur.execute(f"SELECT COUNT(*) FROM `{table}`")
    count = cur.fetchone()[0]
    print(f"  - {table}: {count} 条记录")
print()

# 显示用户表内容
print("【用户表 users】")
cur.execute("SELECT id, username, user_type, real_name FROM users LIMIT 10")
for row in cur.fetchall():
    print(f"  ID={row[0]}, 用户名={row[1]}, 类型={row[2]}, 姓名={row[3] or 'N/A'}")
print()

# 显示工资信息表概览
print("【工资信息表 salary_info】")
cur.execute("SELECT COUNT(*) FROM salary_info")
total = cur.fetchone()[0]
print(f"  总记录数: {total}")
cur.execute("SELECT SUM(net_salary) FROM salary_info")
total_salary = cur.fetchone()[0] or 0
print(f"  工资总额: {total_salary:.2f}")
print()

# 显示员工档案表概览
print("【员工档案表 employees】")
cur.execute("SELECT COUNT(*) FROM employees")
total = cur.fetchone()[0]
print(f"  总记录数: {total}")
cur.execute("SELECT id, name, department, position FROM employees LIMIT 5")
for row in cur.fetchall():
    print(f"  ID={row[0]}, 姓名={row[1]}, 部门={row[2] or 'N/A'}, 职位={row[3] or 'N/A'}")
print()

conn.close()
print("=" * 60)
print("  查看完成")
print("=" * 60)