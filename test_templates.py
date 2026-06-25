"""测试关键页面模板渲染"""
import sys
sys.path.insert(0, '.')

from app import app

# 测试关键路由
test_routes = [
    '/employee/schedule',      # 我的日程
    '/employee/training',      # 培训课程
    '/employee/requisition/list',  # 物品领用
    '/employee/requisition/add',   # 领用申请
    '/employee/benefits',       # 福利中心
    '/employee/notices',        # 公告通知
    '/employee/timeoff/convert', # 补休申请
    # 扩展模块功能
    '/approvals',              # 审批中心
    '/documents',              # 文档中心
    '/feedbacks',              # 意见反馈
    '/surveys',                # 投票问卷
    '/meetings',               # 会议管理
    '/checkin',                # 签到打卡
    '/notifications',          # 消息通知
    '/projects',               # 项目管理
    '/worklogs',               # 工作日志
    '/departments',            # 部门管理
    '/roles',                  # 角色权限
    '/points-mall',            # 积分商城
    # 采购模块
    '/procurement/suppliers',          # 供应商档案
    '/procurement/supplier_products',  # 供应商产品
    '/procurement/purchase_plans',     # 采购计划
    '/procurement/contracts',           # 订货合同
    '/procurement/supply_notices',      # 供货通知
    '/procurement/plan_tracking',       # 计划跟踪
    '/procurement/inspections',         # 请检单
    '/procurement/expenses',            # 部门费用
    '/procurement/quality_rectifications',  # 质量整改
    '/procurement/unqualified_notices',     # 不合格品
    '/procurement/cost_analyses',           # 成本分析
    '/procurement/quality_performance',    # 质量业绩
    '/procurement/workshop_plans',          # 车间计划
    '/procurement/reserve_quota',           # 储备定额
    '/procurement/quality_eval_params',     # 评价参数
    '/procurement/buyer_evaluations',       # 采购员评价
    '/procurement/buyers',                 # 采购员档案
]

print("测试关键页面模板渲染:")
print("-" * 60)

client = app.test_client()

# 先登录
with client.session_transaction() as sess:
    sess['user_id'] = 1  # admin
    sess['username'] = 'admin'
    sess['user_type'] = 'admin'

errors = []
for route in test_routes:
    try:
        response = client.get(route)
        status = response.status_code
        if status == 200:
            # 检查响应内容是否有错误
            content = response.data.decode('utf-8')
            if 'jinja2.exceptions' in content or 'TemplateNotFound' in content or '500 Internal Server Error' in content:
                print(f"✗ {route}: 模板错误")
                errors.append(route)
            else:
                print(f"✓ {route}: 200 OK")
        elif status == 302:
            print(f"⚠ {route}: 302 重定向")
        elif status == 403:
            print(f"✗ {route}: 403 权限不足")
            errors.append(route)
        elif status == 404:
            print(f"✗ {route}: 404 页面不存在")
            errors.append(route)
        else:
            print(f"? {route}: {status}")
    except Exception as e:
        print(f"✗ {route}: 错误 - {str(e)[:50]}")
        errors.append(route)

print("-" * 60)
if errors:
    print(f"发现 {len(errors)} 个有问题的页面:")
    for r in errors:
        print(f"  - {r}")
else:
    print("所有页面测试通过！")
