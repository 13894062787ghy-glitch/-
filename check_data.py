import sqlite3

conn = sqlite3.connect('management.db')
cur = conn.cursor()

tables = {
    '招聘管理': [
        ('job_positions', '职位'),
        ('resumes', '简历'),
        ('interviews', '面试')
    ],
    '培训管理': [
        ('training_courses', '课程'),
        ('training_records', '培训记录'),
        ('training_materials', '培训资料')
    ],
    '绩效管理': [
        ('performance_appraisals', '绩效考核'),
        ('performance_indicators', '考核指标'),
        ('performance_objectives', '绩效目标')
    ],
    '固定资产管理': [
        ('fixed_assets', '资产'),
        ('asset_depreciation', '折旧'),
        ('asset_maintenance', '维修')
    ]
}

print("检查各模块数据...\n")
for module, table_list in tables.items():
    print(f"{module}:")
    for table, name in table_list:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            count = cur.fetchone()[0]
            print(f"  - {name}: {count} 条")
        except sqlite3.OperationalError:
            print(f"  - {name}: 表不存在")
    print()

conn.close()
