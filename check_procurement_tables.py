import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

# 检查所有采购供应管理的表
tables = [
    'buyer_evaluations', 'reserve_quota', 'quality_eval_params',
    'purchase_plans', 'product_contracts', 'supply_plan_notices',
    'plan_tracking', 'inspection_requests', 'department_expenses',
    'quality_rectification', 'unqualified_notices', 'cost_analyses',
    'quality_performances', 'workshop_plans', 'buyers'
]

for table in tables:
    try:
        print(f"\n=== {table} ===")
        cur.execute(f"PRAGMA table_info({table})")
        columns = cur.fetchall()
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
    except Exception as e:
        print(f"  错误: {str(e)}")

conn.close()
