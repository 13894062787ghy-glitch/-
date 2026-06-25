import sqlite3

def check_db(db_name):
    try:
        conn = sqlite3.connect(db_name)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [t[0] for t in cur.fetchall()]
        
        print(f"\n=== {db_name} ===")
        print(f"表数量: {len(tables)}")
        
        # 检查一些常见的表
        common_tables = ['employees', 'salaries', 'attendance', 'leave_requests', 'reimbursements']
        for table in common_tables:
            if table in tables:
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                count = cur.fetchone()[0]
                print(f"  {table}: {count} 条")
        
        conn.close()
        return tables
    except Exception as e:
        print(f"\n=== {db_name} ===")
        print(f"错误: {str(e)}")
        return []

check_db('management.db')
check_db('company_management.db')
check_db('test_company.db')
