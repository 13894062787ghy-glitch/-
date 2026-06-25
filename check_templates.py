"""检查模板文件是否存在"""
import os

# 路由中使用的模板文件
template_files = [
    # 员工端
    'templates/employee/schedule.html',
    'templates/employee/requisition_list.html',
    'templates/employee/requisition_add.html',
    'templates/employee/benefits.html',
    'templates/employee/notices.html',
    'templates/employee/training.html',
    'templates/employee/timeoff_convert.html',
    # 扩展模块
    'templates/approval/list.html',
    'templates/approval/detail.html',
    'templates/document/list.html',
    'templates/feedback/list.html',
    'templates/survey/list.html',
    'templates/survey/form.html',
    'templates/meeting/list.html',
    'templates/meeting/form.html',
    'templates/notification/list.html',
    'templates/worklog/list.html',
    'templates/employee/worklog_list.html',
    'templates/employee/worklog_form.html',
    # 采购模块
    'templates/procurement/suppliers.html',
    'templates/procurement/buyer_form.html',
    'templates/procurement/contract_form.html',
    'templates/procurement/purchase_plan_form.html',
    # 其他
    'templates/rp/list.html',
    'templates/rp/form.html',
]

print("检查模板文件是否存在:")
print("-" * 60)

missing = []
for template in template_files:
    if os.path.exists(template):
        print(f"✓ {template}")
    else:
        print(f"✗ {template} - 文件不存在!")
        missing.append(template)

print("-" * 60)
if missing:
    print(f"发现 {len(missing)} 个缺失的模板文件:")
    for t in missing:
        print(f"  - {t}")
else:
    print("所有模板文件都存在！")
