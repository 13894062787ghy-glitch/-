import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'management.db')

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

cur = conn.cursor()

# 确保users表有user_type字段
try:
    cur.execute("ALTER TABLE users ADD COLUMN user_type TEXT NOT NULL DEFAULT 'employee'")
except:
    pass

# 确保有admin账号
admin = cur.execute("SELECT * FROM users WHERE username='admin'").fetchone()
if not admin:
    cur.execute("INSERT INTO users (username, password, user_type) VALUES (?, ?, 'admin')",
                ('admin', '123456'))
    print("已创建 admin 账号")
else:
    cur.execute("UPDATE users SET user_type='admin', password='123456' WHERE username='admin'")
    print("admin 账号已存在，已重置密码和类型")

# 为每个员工创建账号
employees = cur.execute("SELECT employee_no, employee_name FROM employees").fetchall()
created = 0
skipped = 0

for emp in employees:
    emp_no = emp['employee_no']
    existing = cur.execute("SELECT * FROM users WHERE username=?", (emp_no,)).fetchone()
    if not existing:
        cur.execute("INSERT INTO users (username, password, user_type) VALUES (?, ?, 'employee')",
                    (emp_no, '123456'))
        created += 1
    else:
        cur.execute("UPDATE users SET user_type='employee', password='123456' WHERE username=?", (emp_no,))
        skipped += 1

conn.commit()
conn.close()

print(f"\n员工账号创建完成！")
print(f"新创建: {created} 个")
print(f"已存在: {skipped} 个")
print(f"总计: {len(employees)} 个员工账号")
print(f"\n默认密码: 123456")
print(f"管理员账号: admin / 123456")
print(f"员工登录方式: 工号 / 123456")
