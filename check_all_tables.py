import sqlite3

conn = sqlite3.connect('management.db')

# 检查所有表的结构
tables = [
    'device_stock', 'suppliers', 'supplier_products', 'purchase_plans', 
    'product_contracts', 'supply_plan_notices', 'plan_tracking', 
    'inspection_requests', 'department_expenses', 'quality_rectification',
    'unqualified_notices', 'cost_analyses', 'quality_performances', 'workshop_plans'
]

for table in tables:
    cursor = conn.execute(f"PRAGMA table_info({table})")
    columns = cursor.fetchall()
    print(f"\n{table} 表结构 ({len(columns)}列):")
    for col in columns:
        print(f"  {col[0]}: {col[1]} ({col[2]})")

conn.close()