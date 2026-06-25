import sqlite3
import datetime
import random

print('开始生成多年的历史数据（2023-2026年）...')

# 连接数据库
conn = sqlite3.connect('management.db')
conn.execute('PRAGMA journal_mode=WAL')  # 使用WAL模式提高性能
cur = conn.cursor()

# 现有员工数据
employees = [
    ('EMP001', '张三', '技术部', '软件工程师', '2020-03-15'),
    ('EMP002', '李四', '财务部', '会计', '2019-06-01'),
    ('EMP003', '王五', '人力资源部', '人事经理', '2018-01-10'),
    ('EMP004', '赵六', '采购部', '采购员', '2021-07-20'),
    ('EMP005', '孙七', '生产部', '生产主管', '2020-09-01'),
    ('EMP006', '周八', '采购部', '采购经理', '2017-04-15'),
    ('EMP007', '吴九', '质量部', '质检员', '2021-11-01'),
    ('EMP008', '郑十', '采购部', '采购员', '2022-02-20'),
]

# ========== 1. 删除现有多年数据（保留2026年6月数据）==========
print('\n1. 清理旧数据...')
try:
    cur.execute("DELETE FROM attendance WHERE attendance_date < '2026-06-15'")
    cur.execute("DELETE FROM salary_info WHERE NOT (salary_year = 2026 AND salary_month = 6)")
    cur.execute("DELETE FROM leave_requests WHERE start_date < '2026-06-01'")
    cur.execute("DELETE FROM reimbursements WHERE apply_date < '2026-06-01'")
    cur.execute("DELETE FROM training_records WHERE training_date < '2026-01-01'")
    cur.execute("DELETE FROM performance_appraisals WHERE NOT (appraisal_period LIKE '2026%')")
    conn.commit()
    print('   旧数据已清理')
except Exception as e:
    print(f'   清理时出现错误: {e}')

# ========== 2. 生成多年工资数据（2023-2025年）==========
print('\n2. 生成多年工资数据...')
salary_count = 0

# 基本工资配置
base_salaries = {
    '软件工程师': 12000,
    '会计': 10000,
    '人事经理': 15000,
    '采购员': 9000,
    '生产主管': 11000,
    '采购经理': 14000,
    '质检员': 8500,
    '采购员': 8000,
}

for emp_no, name, dept, position, hire_date in employees:
    base = base_salaries.get(position, 10000)
    
    for year in [2023, 2024, 2025]:
        for month in range(1, 13):
            # 每年有小幅涨薪
            year_factor = 1 + (year - 2023) * 0.08
            
            # 绩效奖金（每季度不同）
            performance = random.choice([0.8, 0.9, 1.0, 1.1, 1.2])
            
            position_salary = int(base * year_factor)
            seniority_salary = int(base * 0.1 * (year - 2020 + 1) / 12)
            fixed_total = position_salary + seniority_salary
            performance_salary = int(fixed_total * 0.2 * performance)
            overtime_salary = random.choice([0, 200, 400, 600]) if random.random() > 0.7 else 0
            
            total_salary = fixed_total + performance_salary + overtime_salary
            
            # 扣除项
            housing_fund = int(total_salary * 0.08)
            endowment = int(total_salary * 0.08)
            medical = int(total_salary * 0.02)
            unemployment = int(total_salary * 0.005)
            income_tax = int(total_salary * 0.03)
            
            net_salary = total_salary - housing_fund - endowment - medical - unemployment - income_tax
            
            sal_no = f'SAL{year}{month:02d}{emp_no[3:]}'
            
            cur.execute('''INSERT INTO salary_info 
                (personal_salary_no, department_no, department_name, employee_name, salary_year, salary_month,
                 position_salary, seniority_salary, fixed_total, performance_salary, overtime_salary,
                 supplement_deduct, one_child_subsidy, housing_subsidy, housing_fund, endowment_insurance,
                 unemployment_insurance, medical_insurance, income_tax, total_salary, net_salary)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (sal_no, f'DEP{dept[:2]}', dept, name, year, month,
                 position_salary, seniority_salary, fixed_total, performance_salary, overtime_salary,
                 0, 100, 600, housing_fund, endowment,
                 unemployment, medical, income_tax, total_salary, net_salary))
            salary_count += 1
            
            # 每1000条提交一次
            if salary_count % 1000 == 0:
                conn.commit()
                print(f'   已生成 {salary_count} 条工资记录...')

conn.commit()
print(f'   已生成 {salary_count} 条工资记录（2023-2025年）')

# ========== 3. 生成多年考勤数据 ==========
print('\n3. 生成多年考勤数据...')
attendance_count = 0

for emp_no, name, dept, position, hire_date in employees:
    hire_dt = datetime.date.fromisoformat(hire_date)
    
    for year in [2023, 2024, 2025]:
        # 生成全年考勤（排除周末）
        for month in range(1, 13):
            # 每月考勤
            days_in_month = 31 if month in [1,3,5,7,8,10,12] else 30
            if month == 2:
                days_in_month = 29 if year % 4 == 0 else 28
            
            for day in range(1, days_in_month + 1):
                try:
                    date = datetime.date(year, month, day)
                except:
                    continue
                
                # 跳过周末
                if date.weekday() >= 5:
                    continue
                
                # 跳过入职前的日期
                if date < hire_dt:
                    continue
                
                # 生成随机考勤状态
                rand = random.random()
                if rand < 0.02:  # 2%概率旷工
                    status = '旷工'
                    check_in = '00:00'
                    check_out = '00:00'
                    late_minutes = 0
                    early_minutes = 0
                    overtime_hours = 0
                elif rand < 0.08:  # 6%概率迟到
                    status = '迟到'
                    late_minutes = random.choice([10, 15, 20, 30])
                    check_in = f'08:{30 + late_minutes:02d}'
                    check_out = '17:30'
                    early_minutes = 0
                    overtime_hours = 0
                elif rand < 0.12:  # 4%概率早退
                    status = '早退'
                    early_minutes = random.choice([10, 15, 20, 30])
                    check_in = '08:30'
                    check_out = f'17:{30 - early_minutes:02d}'
                    late_minutes = 0
                    overtime_hours = 0
                elif rand < 0.15:  # 3%概率加班
                    status = '正常'
                    late_minutes = 0
                    early_minutes = 0
                    overtime_hours = random.choice([1, 2, 3, 4])
                    check_in = '08:30'
                    check_out = f'{17 + overtime_hours}:30'
                else:  # 85%正常
                    status = '正常'
                    late_minutes = 0
                    early_minutes = 0
                    overtime_hours = 0
                    check_in = '08:30'
                    check_out = '17:30'
                
                cur.execute('''INSERT INTO attendance 
                    (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, late_minutes, early_minutes, overtime_hours, remark)
                    VALUES (?,?,?,?,?,?,?,?,?,?)''',
                    (emp_no, name, date.strftime('%Y-%m-%d'), check_in, check_out, status, late_minutes, early_minutes, overtime_hours, ''))
                attendance_count += 1
                
                # 每1000条提交一次
                if attendance_count % 1000 == 0:
                    conn.commit()
                    print(f'   已生成 {attendance_count} 条考勤记录...')

conn.commit()
print(f'   已生成 {attendance_count} 条考勤记录（2023-2025年）')

# ========== 4. 生成多年请假数据 ==========
print('\n4. 生成多年请假数据...')
leave_types = ['事假', '病假', '年假', '婚假', '丧假', '产假', '调休']
leave_statuses = ['已批准', '已批准', '已批准', '已拒绝', '待审批']

leave_count = 0
for emp_no, name, dept, position, hire_date in employees:
    hire_dt = datetime.date.fromisoformat(hire_date)
    
    for year in [2023, 2024, 2025]:
        # 每年生成2-4次请假
        num_leaves = random.randint(2, 4)
        
        for _ in range(num_leaves):
            leave_type = random.choice(leave_types)
            
            # 随机日期
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            start_date = datetime.date(year, month, day)
            
            if start_date < hire_dt:
                continue
            
            # 请假天数
            if leave_type == '病假':
                days = random.choice([1, 1, 2, 3])
            elif leave_type == '年假':
                days = random.randint(3, 7)
            elif leave_type == '婚假':
                days = random.choice([3, 5, 7])
            elif leave_type == '产假':
                days = random.choice([90, 120, 180])
            else:
                days = random.randint(1, 3)
            
            end_date = start_date + datetime.timedelta(days=days)
            
            # 原因
            reasons = {
                '事假': ['家中有事', '个人事务', '处理私事'],
                '病假': ['感冒发烧', '身体不适', '需要检查'],
                '年假': ['年度休假', '外出旅游', '回家探亲'],
                '婚假': ['婚礼筹备', '蜜月旅行'],
                '丧假': ['家人去世', '奔丧'],
                '产假': ['生育小孩'],
                '调休': ['周末加班调休', '节假日加班调休'],
            }
            reason = random.choice(reasons.get(leave_type, ['个人原因']))
            
            status = random.choice(leave_statuses)
            approver = '王五'
            approve_date = (start_date - datetime.timedelta(days=random.randint(1, 5))).strftime('%Y-%m-%d')
            approve_remark = '批准' if status == '已批准' else random.choice(['工作繁忙', '人员紧张', ''])
            
            cur.execute('''INSERT INTO leave_requests 
                (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status, approver, approve_date, approve_remark)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                (emp_no, name, leave_type, start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), 
                 days, reason, status, approver, approve_date, approve_remark))
            leave_count += 1

conn.commit()
print(f'   已生成 {leave_count} 条请假记录（2023-2025年）')

# ========== 5. 生成多年报销数据 ==========
print('\n5. 生成多年报销数据...')
reimb_types = ['交通费', '餐饮费', '差旅费', '通讯费', '办公用品', '招待费', '培训费']
reimb_statuses = ['已批准', '已批准', '已批准', '已拒绝', '待审批']

reimb_count = 0
for emp_no, name, dept, position, hire_date in employees:
    hire_dt = datetime.date.fromisoformat(hire_date)
    
    for year in [2023, 2024, 2025]:
        # 每年生成1-3次报销
        num_reimb = random.randint(1, 3)
        
        for _ in range(num_reimb):
            reimb_type = random.choice(reimb_types)
            apply_date = datetime.date(year, random.randint(1, 12), random.randint(1, 28))
            
            if apply_date < hire_dt:
                continue
            
            # 金额
            amounts = {
                '交通费': (100, 500),
                '餐饮费': (50, 300),
                '差旅费': (500, 3000),
                '通讯费': (50, 150),
                '办公用品': (100, 800),
                '招待费': (200, 1500),
                '培训费': (500, 2000),
            }
            min_amt, max_amt = amounts.get(reimb_type, (100, 1000))
            amount = round(random.uniform(min_amt, max_amt), 2)
            
            # 描述
            descriptions = {
                '交通费': ['出差交通费', '外出办事交通', '客户拜访交通'],
                '餐饮费': ['客户招待', '团队聚餐', '商务餐费'],
                '差旅费': ['外地出差费用', '项目出差', '客户拜访差旅'],
                '通讯费': ['手机话费', '办公电话费'],
                '办公用品': ['购买办公文具', '办公耗材采购', '打印复印费'],
                '招待费': ['客户招待费用', '商务宴请', '礼品费用'],
                '培训费': ['专业培训费用', '技能提升培训', '外部培训'],
            }
            description = random.choice(descriptions.get(reimb_type, ['报销费用']))
            
            status = random.choice(reimb_statuses)
            approver = random.choice(['李四', '王五'])
            approve_date = (apply_date + datetime.timedelta(days=random.randint(1, 3))).strftime('%Y-%m-%d')
            approve_amount = amount if status == '已批准' else 0
            approve_remark = '同意报销' if status == '已批准' else random.choice(['票据不全', '超标', '需核实'])
            
            cur.execute('''INSERT INTO reimbursements 
                (employee_no, employee_name, reimbursement_type, amount, apply_date, description, attachments, status, approver, approve_date, approve_amount, approve_remark)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''',
                (emp_no, name, reimb_type, amount, apply_date.strftime('%Y-%m-%d'), description, '', status, approver, approve_date, approve_amount, approve_remark))
            reimb_count += 1

conn.commit()
print(f'   已生成 {reimb_count} 条报销记录（2023-2025年）')

# ========== 6. 生成多年培训数据 ==========
print('\n6. 生成多年培训数据...')
course_templates = [
    '新员工入职培训',
    '专业技能培训',
    '安全教育培训',
    '管理能力培训',
    '沟通技巧培训',
    '质量管理培训',
    '采购流程培训',
    '财务知识培训',
]

training_count = 0
for year in [2023, 2024, 2025]:
    # 每年举办6-10次培训
    num_trainings = random.randint(6, 10)
    
    for _ in range(num_trainings):
        course_name = random.choice(course_templates)
        
        # 随机培训日期
        month = random.randint(1, 12)
        day = random.randint(1, 25)
        enrollment_date = datetime.date(year, month, day)
        
        # 为每个员工生成参与记录
        for emp_no, name, dept, position, hire_date in employees:
            hire_dt = datetime.date.fromisoformat(hire_date)
            if enrollment_date < hire_dt or random.random() > 0.8:  # 80%参与率
                continue
            
            attendance = random.choice(['已参加', '已参加', '已参加', '已参加', '已缺席'])
            completion_status = random.choice(['已完成', '已完成', '已完成', '已完成', '进行中'])
            score = random.randint(60, 100) if completion_status == '已完成' else None
            certificate_no = f'CERT{year}{month:02d}{emp_no[3:]}' if completion_status == '已完成' else ''
            remark = f'培训得分{score}' if score else ''
            
            cur.execute('''INSERT INTO training_records 
                (course_id, course_name, employee_no, employee_name, department, enrollment_date, attendance, completion_status, score, certificate_no, remark)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                (random.randint(1, 10), course_name, emp_no, name, dept, enrollment_date.strftime('%Y-%m-%d'), attendance, completion_status, score, certificate_no, remark))
            training_count += 1
            
            if training_count % 500 == 0:
                conn.commit()
                print(f'   已生成 {training_count} 条培训记录...')

conn.commit()
print(f'   已生成 {training_count} 条培训记录（2023-2025年）')

# ========== 7. 生成多年绩效数据 ==========
print('\n7. 生成多年绩效数据...')
performance_count = 0

for emp_no, name, dept, position, hire_date in employees:
    hire_dt = datetime.date.fromisoformat(hire_date)
    
    for year in [2023, 2024, 2025]:
        # 每年4个季度
        for quarter in range(1, 5):
            period = f'{year}-Q{quarter}'
            
            if hire_dt > datetime.date(year, quarter * 3, 28):
                continue
            
            # 绩效评分
            objectives_score = random.randint(60, 100)
            performance_score = random.randint(60, 100)
            attitude_score = random.randint(60, 100)
            teamwork_score = random.randint(60, 100)
            
            total_score = (objectives_score + performance_score + attitude_score + teamwork_score) / 4
            
            # 等级
            if total_score >= 90:
                grade = 'A'
            elif total_score >= 80:
                grade = 'B'
            elif total_score >= 70:
                grade = 'C'
            else:
                grade = 'D'
            
            comments = [
                '工作表现优秀，按时完成任务',
                '积极配合团队工作，有责任心',
                '专业能力有待提升',
                '需加强时间管理',
                '工作态度认真，表现良好',
            ]
            comment = random.choice(comments)
            
            evaluator = '王五'
            appraisal_date = datetime.date(year, quarter * 3, 28).strftime('%Y-%m-%d')
            status = random.choice(['已完成', '已完成', '待评估'])
            
            cur.execute('''INSERT INTO performance_appraisals 
                (employee_no, employee_name, department, appraisal_period, appraisal_date, evaluator, 
                 objectives_score, performance_score, attitude_score, teamwork_score, 
                 total_score, grade, comments, status)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (emp_no, name, dept, period, appraisal_date, evaluator, 
                 objectives_score, performance_score, attitude_score, teamwork_score, 
                 total_score, grade, comment, status))
            performance_count += 1

conn.commit()
print(f'   已生成 {performance_count} 条绩效记录（2023-2025年）')

# ========== 8. 生成设备维护历史 ==========
print('\n8. 生成多年设备维护数据...')
maintenance_count = 0

device_codes = ['DEV001', 'DEV002', 'DEV003', 'DEV004', 'DEV005']
device_names = {
    'DEV001': 'CNC加工中心',
    'DEV002': '注塑机',
    'DEV003': '激光切割机',
    'DEV004': '数控机床',
    'DEV005': '3D打印机',
}
maintenance_types = ['日常保养', '定期检修', '故障维修', '设备升级']
maintenance_statuses = ['已完成', '已完成', '已完成', '进行中']

for device_code in device_codes:
    for year in [2023, 2024, 2025]:
        # 每年3-5次维护
        num_maintenance = random.randint(3, 5)
        
        for _ in range(num_maintenance):
            maint_type = random.choice(maintenance_types)
            maint_date = datetime.date(year, random.randint(1, 12), random.randint(1, 28))
            cost = round(random.uniform(500, 5000), 2)
            status = random.choice(maintenance_statuses)
            maintenance_company = random.choice(['内部维修', '外协维修-供应商', '外协维修-第三方'])
            description = random.choice(['设备运行正常', '已更换易损件', '维修完成', '保养完成'])
            remark = random.choice(['设备运行正常', '已更换易损件', '需持续观察', ''])
            
            try:
                cur.execute('''INSERT INTO asset_maintenance 
                    (asset_code, asset_name, maintenance_type, maintenance_date, maintenance_cost, description, maintenance_company, status, remark)
                    VALUES (?,?,?,?,?,?,?,?,?)''',
                    (device_code, device_names[device_code], maint_type, maint_date.strftime('%Y-%m-%d'), cost, description, maintenance_company, status, remark))
                maintenance_count += 1
            except Exception as e:
                pass

conn.commit()
print(f'   已生成 {maintenance_count} 条设备维护记录（2023-2025年）')

print('\n' + '='*60)
print('所有多年历史数据生成完成！')
print('='*60)

conn.close()
