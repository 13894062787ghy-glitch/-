import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print('=' * 60)
print('  数据恢复验证报告')
print('=' * 60)

# 人力资源管理模块
print('\n【人力资源管理】')
tables = {
    'employees': '员工档案',
    'attendance': '考勤记录',
    'leave_requests': '请假记录',
    'reimbursements': '报销记录',
}
for table, name in tables.items():
    cur.execute(f'SELECT COUNT(*) FROM {table}')
    count = cur.fetchone()[0]
    print(f'  {name}: {count} 条')

# 工资管理模块
print('\n【工资管理】')
cur.execute('SELECT COUNT(*) FROM salary_info')
count = cur.fetchone()[0]
print(f'  工资记录: {count} 条')

# 设备管理模块
print('\n【设备管理】')
tables = {
    'device_info': '设备信息',
    'device_stock': '设备库存',
    'device_inout': '出入库记录',
    'device_purchase': '采购计划',
}
for table, name in tables.items():
    cur.execute(f'SELECT COUNT(*) FROM {table}')
    count = cur.fetchone()[0]
    print(f'  {name}: {count} 条')

# 采购供应管理模块
print('\n【采购供应管理】')
tables = {
    'suppliers': '供应商',
    'supplier_products': '供应商产品',
    'buyers': '采购员',
    'buyer_evaluations': '采购员评价',
    'reserve_quota': '储备定额',
    'quality_eval_params': '质量评定参数',
    'purchase_plans': '采购计划',
    'product_contracts': '订货合同',
    'supply_plan_notices': '供货计划通知',
    'plan_tracking': '计划跟踪',
    'inspection_requests': '报检申请',
    'department_expenses': '科室费用',
    'quality_rectification': '质量整改',
    'unqualified_notices': '不合格品通知',
    'cost_analyses': '成本分析',
    'quality_performances': '质量业绩',
    'workshop_plans': '车间计划',
}
for table, name in tables.items():
    try:
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        count = cur.fetchone()[0]
        print(f'  {name}: {count} 条')
    except:
        print(f'  {name}: 表不存在')

# 招聘管理模块
print('\n【招聘管理】')
tables = {
    'job_positions': '职位',
    'resumes': '简历',
    'interviews': '面试记录',
}
for table, name in tables.items():
    try:
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        count = cur.fetchone()[0]
        print(f'  {name}: {count} 条')
    except:
        print(f'  {name}: 表不存在')

# 培训管理模块
print('\n【培训管理】')
tables = {
    'training_courses': '培训课程',
    'training_records': '培训记录',
}
for table, name in tables.items():
    try:
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        count = cur.fetchone()[0]
        print(f'  {name}: {count} 条')
    except:
        print(f'  {name}: 表不存在')

# 绩效管理模块
print('\n【绩效管理】')
tables = {
    'performance_objectives': '绩效目标',
    'performance_appraisals': '绩效考核',
    'performance_indicators': '绩效指标',
}
for table, name in tables.items():
    try:
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        count = cur.fetchone()[0]
        print(f'  {name}: {count} 条')
    except:
        print(f'  {name}: 表不存在')

# 固定资产管理模块
print('\n【固定资产管理】')
tables = {
    'fixed_assets': '固定资产',
    'asset_depreciation': '资产折旧',
    'asset_maintenance': '资产维护',
}
for table, name in tables.items():
    try:
        cur.execute(f'SELECT COUNT(*) FROM {table}')
        count = cur.fetchone()[0]
        print(f'  {name}: {count} 条')
    except:
        print(f'  {name}: 表不存在')

print('\n' + '=' * 60)
print('  验证完成')
print('=' * 60)

conn.close()
