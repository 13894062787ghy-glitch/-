"""测试关键页面是否正常访问"""
import sys
sys.path.insert(0, '.')

from app import app

# 测试关键路由
test_routes = [
    # 员工端关键功能
    '/employee/schedule',      # 我的日程
    '/employee/requisition/list',  # 物品领用
    '/employee/requisition/add',   # 领用申请
    '/employee/benefits',       # 福利中心
    '/employee/notices',        # 公告通知
    '/employee/training',       # 培训课程
    '/employee/timeoff/convert', # 补休申请
    # 扩展模块功能
    '/approvals',              # 审批中心
    '/documents',              # 文档中心
    '/feedbacks',              # 意见反馈
    '/surveys',                # 投票问卷
    '/meetings',               # 会议管理
    '/checkin',                # 签到打卡
    '/notifications',          # 消息通知
]

print("测试关键页面访问状态:")
print("-" * 60)

client = app.test_client()

# 先登录
with client.session_transaction() as sess:
    sess['user_id'] = 1  # admin
    sess['username'] = 'admin'
    sess['user_type'] = 'admin'

for route in test_routes:
    try:
        response = client.get(route)
        status = response.status_code
        if status == 200:
            print(f"✓ {route}: 200 OK")
        elif status == 302:
            print(f"⚠ {route}: 302 重定向 (可能需要登录)")
        elif status == 403:
            print(f"✗ {route}: 403 权限不足")
        elif status == 404:
            print(f"✗ {route}: 404 页面不存在")
        else:
            print(f"? {route}: {status}")
    except Exception as e:
        print(f"✗ {route}: 错误 - {e}")

print("-" * 60)
print("测试完成")
