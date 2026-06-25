"""
生成扩展模块测试数据
"""
import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = 'management.db'

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_test_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 获取员工列表
    employees = conn.execute('SELECT * FROM employees LIMIT 50').fetchall()
    if not employees:
        print("没有员工数据，跳过生成")
        return
    
    emp_list = [dict(e) for e in employees]
    
    print("开始生成扩展模块测试数据...")
    
    # 1. 部门数据
    departments = [
        ('DEPT001', '总裁办', 0, '张伟', '13800000001', '公司最高决策机构', 1),
        ('DEPT002', '技术部', 0, '李明', '13800000002', '负责产品研发和技术支持', 2),
        ('DEPT003', '市场部', 0, '王芳', '13800000003', '负责市场推广和销售', 3),
        ('DEPT004', '人力资源部', 0, '刘洋', '13800000004', '负责招聘培训和人事管理', 4),
        ('DEPT005', '财务部', 0, '陈静', '13800000005', '负责财务核算和资金管理', 5),
        ('DEPT006', '行政部', 0, '赵敏', '13800000006', '负责行政后勤和办公管理', 6),
        ('DEPT007', '研发一部', 2, '周强', '13800000007', '前端后端开发', 7),
        ('DEPT008', '研发二部', 2, '吴磊', '13800000008', '测试运维', 8),
        ('DEPT009', '销售一部', 3, '郑华', '13800000009', '华东区销售', 9),
        ('DEPT010', '销售二部', 3, '孙丽', '13800000010', '华南区销售', 10),
    ]
    
    for dept in departments:
        try:
            cur.execute('''INSERT OR IGNORE INTO departments 
                (dept_no, dept_name, parent_id, dept_head, phone, description, sort_order, status)
                VALUES (?,?,?,?,?,?,?,'在职')''', dept)
        except:
            pass
    print(f"  ✓ 部门数据: {len(departments)} 条")
    
    # 2. 角色数据
    roles = [
        ('超级管理员', 'super_admin', '拥有所有系统权限', 'all', '启用'),
        ('部门经理', 'dept_manager', '部门管理权限', 'employee,attendance,leave', '启用'),
        ('普通员工', 'employee', '普通员工权限', 'profile,salary,attendance', '启用'),
        ('财务人员', 'finance', '财务相关权限', 'salary,reimbursement', '启用'),
        ('人事专员', 'hr', '人事管理权限', 'employee,recruitment,training', '启用'),
    ]
    
    for role in roles:
        try:
            cur.execute('''INSERT OR IGNORE INTO roles 
                (role_name, role_code, description, permissions, status)
                VALUES (?,?,?,?,?)''', role)
        except:
            pass
    print(f"  ✓ 角色数据: {len(roles)} 条")
    
    # 3. 审批数据
    approval_types = ['请假审批', '报销审批', '加班审批', '采购审批', '用章审批']
    statuses = ['待审批', '已通过', '已拒绝']
    
    for i in range(30):
        emp = random.choice(emp_list)
        atype = random.choice(approval_types)
        status = random.choice(statuses)
        approval_no = f'AP{2026000 + i}'
        
        cur.execute('''INSERT OR IGNORE INTO approvals 
            (approval_no, approval_type, related_id, applicant_no, applicant_name, department,
             title, content, status, current_approver)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (approval_no, atype, i+1, emp['employee_no'], emp['employee_name'],
             emp['department'], f'{emp["employee_name"]}的{atype}', 
             f'申请{atype}，请审批。', status, 'admin'))
    print(f"  ✓ 审批数据: 30 条")
    
    # 4. 工作日志
    log_types = ['日报', '周报']
    today = datetime.now()
    
    for i in range(100):
        emp = random.choice(emp_list)
        log_type = random.choice(log_types)
        days_ago = random.randint(0, 30)
        log_date = (today - timedelta(days=days_ago)).strftime('%Y-%m-%d')
        
        contents = [
            '完成了系统登录模块的开发和测试工作',
            '参加了部门周会，讨论了下阶段工作安排',
            '处理了客户反馈的几个bug',
            '完成了本月的财务报表编制',
            '面试了3名候选人，其中1人进入复试',
            '整理了项目文档，更新了知识库',
            '与客户进行了需求沟通，确认了方案',
            '完成了新员工的入职培训',
        ]
        
        cur.execute('''INSERT OR IGNORE INTO work_logs 
            (log_type, employee_no, employee_name, department, log_date, content, plan, problem, status)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (log_type, emp['employee_no'], emp['employee_name'], emp['department'],
             log_date, random.choice(contents), '继续推进项目进度', '无', '已提交'))
    print(f"  ✓ 工作日志: 100 条")
    
    # 5. 会议管理
    rooms = ['第一会议室', '第二会议室', '大会议室', '培训室', '多功能厅']
    organizers = ['张伟', '李明', '王芳', '刘洋', '陈静']
    
    for i in range(20):
        meeting_no = f'MTG{2026000 + i}'
        days_offset = random.randint(-10, 20)
        mdate = (today + timedelta(days=days_offset)).strftime('%Y-%m-%d')
        start_h = random.randint(9, 16)
        start_time = f'{start_h:02d}:00'
        end_time = f'{start_h+1:02d}:00'
        
        titles = [
            '产品需求评审会', '技术方案讨论会', '项目进度汇报会',
            '周例会', '月度总结会', '新员工入职培训',
            '客户方案沟通会', '质量分析会', '安全培训会议',
        ]
        
        status = '已结束' if days_offset < 0 else ('进行中' if days_offset == 0 else '未开始')
        
        cur.execute('''INSERT OR IGNORE INTO meetings 
            (meeting_no, title, room, meeting_date, start_time, end_time, organizer, participants, content, status)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (meeting_no, random.choice(titles), random.choice(rooms), mdate,
             start_time, end_time, random.choice(organizers),
             '张伟,李明,王芳,刘洋', '讨论项目相关事宜', status))
    print(f"  ✓ 会议数据: 20 条")
    
    # 6. 项目管理
    project_types = ['研发项目', '市场项目', '运营项目', '客户项目']
    statuses = ['进行中', '已完成', '已暂停']
    
    for i in range(10):
        project_no = f'PRJ{2026000 + i}'
        names = [
            '智能办公系统', '移动端APP开发', '市场推广活动', '客户定制项目',
            '数据中台建设', 'CRM系统升级', '电商平台优化', '员工培训系统',
            '财务系统改造', '供应链管理系统'
        ]
        start_days = random.randint(60, 180)
        end_days = random.randint(0, 60)
        start_date = (today - timedelta(days=start_days)).strftime('%Y-%m-%d')
        end_date = (today + timedelta(days=end_days)).strftime('%Y-%m-%d')
        progress = min(100, int((start_days / (start_days + end_days)) * 100))
        
        cur.execute('''INSERT OR IGNORE INTO projects 
            (project_no, project_name, project_type, manager, members, start_date, end_date,
             progress, budget, cost, description, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
            (project_no, names[i], random.choice(project_types),
             random.choice(organizers), '张伟,李明,周强',
             start_date, end_date, progress,
             random.randint(50000, 500000), random.randint(10000, 300000),
             f'{names[i]}项目', random.choice(statuses)))
        
        # 每个项目加3-5个任务
        for j in range(random.randint(3, 5)):
            task_names = ['需求分析', '系统设计', '编码开发', '测试验证', '部署上线', '文档编写', '用户培训']
            cur.execute('''INSERT OR IGNORE INTO project_tasks 
                (project_id, task_name, assignee, priority, start_date, due_date, progress, description, status)
                VALUES (?,?,?,?,?,?,?,?,?)''',
                (i+1, random.choice(task_names), random.choice(emp_list)['employee_name'],
                 random.choice(['高', '中', '低']), start_date, end_date,
                 random.randint(0, 100), '任务描述', 
                 random.choice(['待开始', '进行中', '已完成'])))
    print(f"  ✓ 项目数据: 10 个项目, ~40 个任务")
    
    # 7. 消息通知
    notif_types = ['系统', '审批', '通知', '公告']
    for i in range(50):
        emp = random.choice(emp_list)
        ntype = random.choice(notif_types)
        titles = [
            '您有新的审批待处理', '系统维护通知', '本月工资已发放',
            '新员工入职欢迎', '培训课程更新', '会议提醒',
            '假期申请状态更新', '绩效考核通知', '节日祝福'
        ]
        
        cur.execute('''INSERT OR IGNORE INTO notifications 
            (receiver_no, receiver_name, type, title, content, is_read)
            VALUES (?,?,?,?,?,?)''',
            (emp['employee_no'], emp['employee_name'], ntype,
             random.choice(titles), '通知内容详情',
             random.choice([0, 0, 0, 1])))
    print(f"  ✓ 消息通知: 50 条")
    
    # 8. 文档中心
    categories = ['制度规范', '培训资料', '合同模板', '其他']
    authors = ['张伟', '李明', '刘洋', '陈静']
    
    for i in range(20):
        doc_no = f'DOC{2026000 + i}'
        titles = [
            '员工手册', '考勤管理制度', '财务报销制度', '安全管理规定',
            '新员工入职培训', '产品使用指南', '技术开发规范',
            '合同模板-采购', '合同模板-服务', '保密协议模板',
            '办公软件使用教程', '项目管理流程', '绩效考核办法',
            '薪酬福利制度', '培训管理制度', '会议管理制度',
        ]
        
        cur.execute('''INSERT OR IGNORE INTO documents 
            (doc_no, title, category, author, downloads, description, permission)
            VALUES (?,?,?,?,?,?,?)''',
            (doc_no, titles[i % len(titles)], random.choice(categories),
             random.choice(authors), random.randint(5, 200),
             '文档详细描述', '全员可见'))
    print(f"  ✓ 文档数据: 20 条")
    
    # 9. 意见反馈
    for i in range(15):
        emp = random.choice(emp_list)
        fb_no = f'FB{2026000 + i}'
        ftypes = ['建议', '投诉', 'Bug反馈', '功能需求', '其他']
        titles = [
            '希望增加移动端APP', '建议优化系统响应速度', '食堂菜品可以再丰富些',
            '希望增加更多培训课程', '考勤打卡定位不准', '建议增加年假天数',
            '报销流程可以简化', '希望有更多团建活动', '办公设备需要更新',
        ]
        contents = [
            '随着移动办公的普及，希望公司能开发移动端APP，方便员工随时随地处理工作。',
            '最近系统有时候比较卡，特别是下午高峰期，希望能优化一下服务器性能。',
            '建议食堂增加一些菜品选择，每天的菜品种类比较少。',
        ]
        
        is_anon = random.choice([0, 0, 1])
        status = random.choice(['待处理', '处理中', '已处理'])
        reply = '感谢您的反馈，我们会认真考虑。' if status == '已处理' else None
        
        cur.execute('''INSERT OR IGNORE INTO feedbacks 
            (feedback_no, employee_no, employee_name, type, title, content, is_anonymous, status, reply, reply_at)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (fb_no, emp['employee_no'], emp['employee_name'] if not is_anon else '',
             random.choice(ftypes), random.choice(titles), random.choice(contents),
             is_anon, status, reply, 
             (today - timedelta(days=random.randint(0, 10))).strftime('%Y-%m-%d %H:%M:%S') if status == '已处理' else None))
    print(f"  ✓ 意见反馈: 15 条")
    
    # 10. 奖惩管理
    for i in range(20):
        emp = random.choice(emp_list)
        rp_no = f'RP{2026000 + i}'
        rp_type = random.choice(['奖励', '惩罚'])
        categories = ['月度优秀', '项目奖金', '年终奖励', '全勤奖',
                      '迟到罚款', '工作失误', '违反纪律']
        amounts = [500, 1000, 2000, 3000, 5000, 10000] if rp_type == '奖励' else [100, 200, 500, 1000]
        
        cur.execute('''INSERT OR IGNORE INTO rewards_punishments 
            (rp_no, employee_no, employee_name, department, type, category, amount, reason, rp_date, approver, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
            (rp_no, emp['employee_no'], emp['employee_name'], emp['department'],
             rp_type, random.choice(categories), random.choice(amounts),
             f'因{random.choice(["表现优秀","工作认真","项目成果","迟到早退"])}，给予{rp_type}',
             (today - timedelta(days=random.randint(0, 90))).strftime('%Y-%m-%d'),
             'admin', ''))
    print(f"  ✓ 奖惩数据: 20 条")
    
    # 11. 调岗调薪
    for i in range(10):
        emp = random.choice(emp_list)
        change_no = f'PC{2026000 + i}'
        change_types = ['调岗', '调薪', '调岗调薪', '晋升']
        
        old_dept = emp['department']
        new_dept = random.choice([e['department'] for e in emp_list if e['department'] != old_dept]) if random.random() > 0.5 else old_dept
        old_salary = random.randint(8000, 20000)
        new_salary = old_salary + random.randint(500, 3000)
        
        cur.execute('''INSERT OR IGNORE INTO position_changes 
            (change_no, employee_no, employee_name, change_type, old_dept, old_position, old_salary,
             new_dept, new_position, new_salary, effective_date, reason, approver, status, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (change_no, emp['employee_no'], emp['employee_name'],
             random.choice(change_types), old_dept, emp['position'], old_salary,
             new_dept, '高级' + emp['position'], new_salary,
             (today - timedelta(days=random.randint(30, 180))).strftime('%Y-%m-%d'),
             '工作表现优秀', 'admin', '已生效', ''))
    print(f"  ✓ 调岗调薪: 10 条")
    
    # 12. 离职管理
    for i in range(5):
        emp = random.choice(emp_list)
        res_no = f'RES{2026000 + i}'
        types = ['主动辞职', '合同到期', '辞退', '退休']
        reasons = ['个人发展', '薪资待遇', '家庭原因', '工作压力大', '职业规划调整']
        
        cur.execute('''INSERT OR IGNORE INTO resignations 
            (res_no, employee_no, employee_name, department, position, type, reason, apply_date, last_date, handover_person, approver, status, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (res_no, emp['employee_no'], emp['employee_name'], emp['department'],
             emp['position'], random.choice(types), random.choice(reasons),
             (today - timedelta(days=random.randint(30, 90))).strftime('%Y-%m-%d'),
             (today - timedelta(days=random.randint(0, 30))).strftime('%Y-%m-%d'),
             random.choice(emp_list)['employee_name'], 'admin',
             random.choice(['待审批', '已批准', '已离职']), ''))
    print(f"  ✓ 离职数据: 5 条")
    
    # 13. 入职管理
    for i in range(8):
        ob_no = f'OB{2026000 + i}'
        names = ['王小二', '赵小五', '钱小六', '孙小七', '周小八', '吴小九', '郑小十', '冯小一']
        positions = ['软件工程师', '产品经理', 'UI设计师', '测试工程师', '销售专员', '行政助理']
        
        cur.execute('''INSERT OR IGNORE INTO onboarding 
            (onboarding_no, candidate_name, phone, email, position, department, status, offer_sent)
            VALUES (?,?,?,?,?,?,?,?)''',
            (ob_no, names[i], f'138{random.randint(10000000, 99999999)}',
             f'candidate{i}@example.com', random.choice(positions),
             random.choice([d[1] for d in departments]),
             random.choice(['待入职', '已发Offer', '已入职', '已取消']),
             random.choice([0, 1])))
    print(f"  ✓ 入职数据: 8 条")
    
    # 14. 投票/问卷
    for i in range(6):
        survey_no = f'SV{2026000 + i}'
        stypes = ['投票', '问卷']
        titles = [
            '年会节目投票', '员工满意度调查', '团建活动地点投票',
            '食堂菜品满意度调查', '培训需求调研', '办公环境改善建议'
        ]
        options_list = [
            '唱歌,跳舞,小品,魔术',
            '',
            '爬山,烧烤,密室逃脱,旅游',
            '非常满意,满意,一般,不满意',
            '技术培训,管理培训,软技能培训,其他',
            ''
        ]
        
        cur.execute('''INSERT OR IGNORE INTO surveys 
            (survey_no, title, type, description, options, end_date, is_anonymous, creator, status)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (survey_no, titles[i], random.choice(stypes),
             f'请积极参与{titles[i]}', options_list[i],
             (today + timedelta(days=random.randint(7, 30))).strftime('%Y-%m-%d'),
             1, 'admin', '进行中'))
    print(f"  ✓ 投票问卷: 6 条")
    
    # 15. 积分商城
    items = [
        ('星巴克咖啡券', 500, 100, '中杯咖啡兑换券'),
        ('电影票', 800, 50, '2D/3D通兑电影票'),
        ('京东购物卡', 1000, 30, '100元面值'),
        ('小米充电宝', 1500, 20, '10000mAh移动电源'),
        ('罗技无线鼠标', 2000, 15, 'M185无线鼠标'),
        ('小米手环', 2500, 10, '智能运动手环'),
        ('机械键盘', 5000, 5, 'cherry轴机械键盘'),
        ('蓝牙耳机', 3000, 8, '无线降噪耳机'),
        ('保温杯', 600, 50, '500ml不锈钢保温杯'),
        ('笔记本套装', 300, 100, '笔记本+签字笔套装'),
    ]
    
    for item in items:
        cur.execute('''INSERT OR IGNORE INTO points_mall 
            (item_name, points, stock, description, status)
            VALUES (?,?,?,?, '上架')''', item)
    print(f"  ✓ 积分商品: {len(items)} 件")
    
    # 员工积分
    for emp in emp_list[:30]:
        total = random.randint(100, 5000)
        used = random.randint(0, total)
        cur.execute('''INSERT OR IGNORE INTO employee_points 
            (employee_no, total_points, used_points, updated_at)
            VALUES (?,?,?,?)''',
            (emp['employee_no'], total, used, 
             datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    print(f"  ✓ 员工积分: 30 条")
    
    # 16. 签到记录
    for emp in emp_list[:20]:
        for day in range(7):
            check_date = (today - timedelta(days=day)).strftime('%Y-%m-%d')
            weekday = (today - timedelta(days=day)).weekday()
            
            if weekday < 5:  # 工作日
                checkin_h = random.randint(8, 9)
                checkin_m = random.randint(0, 59)
                checkout_h = random.randint(17, 19)
                checkout_m = random.randint(0, 59)
                
                status = '正常' if checkin_h < 9 else '迟到'
                
                cur.execute('''INSERT OR IGNORE INTO checkins 
                    (employee_no, checkin_date, checkin_time, checkout_time, location, status, remark)
                    VALUES (?,?,?,?,?,?,?)''',
                    (emp['employee_no'], check_date,
                     f'{checkin_h:02d}:{checkin_m:02d}:00',
                     f'{checkout_h:02d}:{checkout_m:02d}:00',
                     '公司', status, ''))
    print(f"  ✓ 签到记录: 约 140 条")
    
    conn.commit()
    conn.close()
    print("\n✓ 所有扩展模块测试数据生成完成！")

if __name__ == '__main__':
    generate_test_data()
