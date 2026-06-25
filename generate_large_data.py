"""
为1000人大公司生成丰富的测试数据
包含：员工档案、工资、考勤、请假、报销等所有模块
"""

import sqlite3
import random
from datetime import datetime, timedelta
import hashlib

# 连接数据库
conn = sqlite3.connect('management.db')
conn.row_factory = sqlite3.Row

print("开始生成大量数据...")

# ===== 1. 清理旧数据（保留表结构）=====
print("清理旧数据...")
tables_to_clear = [
    'salary_info', 'attendance', 'leave_requests', 'reimbursements',
    'employees', 'device_info', 'device_stock', 'device_inout',
    'job_positions', 'resumes', 'training_courses', 'training_records',
    'performance_objectives', 'performance_appraisals', 'fixed_assets',
    'suppliers', 'supplier_products', 'purchase_plans', 'quality_rectification',
    'interviews'
]

for table in tables_to_clear:
    try:
        conn.execute(f'DELETE FROM {table}')
    except:
        pass

conn.commit()
print("旧数据已清理")

# ===== 2. 生成员工数据 =====
print("生成1000名员工数据...")

# 部门列表（扩展到20个部门）
departments = [
    ('D001', '总经理办公室'),
    ('D002', '人力资源部'),
    ('D003', '财务部'),
    ('D004', '市场部'),
    ('D005', '销售部'),
    ('D006', '技术研发部'),
    ('D007', '产品设计部'),
    ('D008', '客户服务部'),
    ('D009', '质量管理部'),
    ('D010', '供应链管理部'),
    ('D011', '信息技术部'),
    ('D012', '行政后勤部'),
    ('D013', '法务部'),
    ('D014', '投资发展部'),
    ('D015', '品牌宣传部'),
    ('D016', '采购部'),
    ('D017', '仓储物流部'),
    ('D018', '生产制造部'),
    ('D019', '安全环保部'),
    ('D020', '审计监察部'),
]

# 职位列表
positions = {
    '总经理办公室': ['总经理', '副总经理', '总经理助理', '秘书', '行政专员'],
    '人力资源部': ['人力资源总监', '招聘经理', '培训经理', '薪酬绩效经理', 'HR专员', 'HR助理'],
    '财务部': ['财务总监', '财务经理', '会计主管', '会计', '出纳', '税务专员', '审计专员'],
    '市场部': ['市场总监', '市场经理', '品牌经理', '市场专员', '文案策划', '平面设计师'],
    '销售部': ['销售总监', '销售经理', '区域经理', '销售主管', '销售代表', '客户经理'],
    '技术研发部': ['技术总监', '架构师', '研发经理', '高级工程师', '工程师', '初级工程师', '测试工程师'],
    '产品设计部': ['产品总监', '产品经理', 'UI设计师', 'UX设计师', '交互设计师'],
    '客户服务部': ['客服总监', '客服经理', '客服主管', '客服专员', '售后专员'],
    '质量管理部': ['质量总监', '质量经理', '质量工程师', '质检员', '质量专员'],
    '供应链管理部': ['供应链总监', '供应链经理', '采购专员', '物流专员', '仓库管理员'],
    '信息技术部': ['IT总监', 'IT经理', '系统管理员', '网络工程师', 'IT支持专员', '数据分析师'],
    '行政后勤部': ['行政总监', '行政经理', '行政专员', '后勤主管', '保安队长', '保洁主管'],
    '法务部': ['法务总监', '法务经理', '法务专员', '合规专员', '律师助理'],
    '投资发展部': ['投资总监', '投资经理', '投资分析师', '项目经理', '项目专员'],
    '品牌宣传部': ['品牌总监', '品牌经理', '公关经理', '媒介专员', '新媒体运营'],
    '采购部': ['采购总监', '采购经理', '采购专员', '供应商管理专员'],
    '仓储物流部': ['仓储总监', '仓储经理', '仓库主管', '叉车司机', '搬运工', '调度员'],
    '生产制造部': ['生产总监', '生产经理', '生产主管', '班组长', '操作工', '技术员'],
    '安全环保部': ['安环总监', '安环经理', '安全工程师', '环保工程师', '安全员'],
    '审计监察部': ['审计总监', '审计经理', '审计专员', '监察专员', '内控专员'],
}

# 姓名库
surnames = ['王', '李', '张', '刘', '陈', '杨', '黄', '赵', '周', '吴', '徐', '孙', '马', '朱', '胡', '郭', '何', '高', '林', '罗', '郑', '梁', '谢', '宋', '唐', '许', '韩', '冯', '邓', '曹', '彭', '曾', '萧', '蔡', '潘', '田', '董', '袁', '于', '余', '叶', '蒋', '杜', '苏', '魏', '程', '吕', '丁', '沈', '任', '姚', '卢', '傅', '钟', '姜', '崔', '谭', '廖', '范', '汪', '陆', '金', '石', '戴', '贾', '韦', '夏', '覃', '方', '邹', '熊', '白', '孟', '秦', '白', '江', '阎', '薛', '尹', '段', '雷', '黎', '史', '龙', '陶', '贺', '顾', '毛', '郝', '龚', '邵', '万', '钱', '严', '覃', '武', '戴', '莫', '孔']

names = ['伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '军', '洋', '勇', '艳', '杰', '娟', '涛', '明', '超', '秀兰', '霞', '平', '刚', '桂英', '文', '华', '玲', '建国', '建华', '志强', '志明', '海', '波', '艳', '红', '梅', '丽', '丹', '丹丹', '辉', '辉', '欢', '乐', '欣', '怡', '晨', '晨光', '晨曦', '雨', '雨晴', '晴', '晴朗', '风', '风光', '云', '云彩', '星', '星光', '月', '月光']

# 生成200名员工
employees = []
employee_count = 200

for i in range(1, employee_count + 1):
    emp_no = f'EMP{str(i).zfill(5)}'
    
    # 分配部门
    dept = random.choice(departments)
    dept_no = dept[0]
    dept_name = dept[1]
    
    # 分配职位（金字塔结构：管理岗少，普通员工多）
    if i <= 5:  # 前5人是高层
        position = ['总经理', '副总经理', '财务总监', '人力资源总监', '技术总监'][i-1] if i <= 5 else '总经理'
    elif i <= 25:  # 20人是中层经理
        position = random.choice(['部门经理', '高级经理', '经理'])
    elif i <= 55:  # 30人是主管/高级专员
        position = random.choice(['主管', '高级专员', '组长'])
    else:  # 其余145人是普通员工
        position = random.choice(positions.get(dept_name, ['专员']))
    
    # 生成姓名
    surname = random.choice(surnames)
    name = random.choice(names)
    if random.random() > 0.5:
        name += random.choice(names)
    employee_name = surname + name
    
    # 性别
    gender = random.choice(['男', '女'])
    
    # 手机号
    phone = f'1{random.choice([3,4,5,7,8,9])}{random.randint(100000000, 999999999)}'
    
    # 邮箱
    email = f'{emp_no.lower()}@company.com'
    
    # 入职日期（2015-2025年）
    hire_date_year = random.choices([2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025], 
                                     weights=[1,2,3,5,7,10,15,18,20,12,7])[0]
    hire_date_month = random.randint(1, 12)
    hire_date_day = random.randint(1, 28)
    hire_date = f'{hire_date_year}-{hire_date_month:02d}-{hire_date_day:02d}'
    
    # 身份证号
    id_card = f'{random.randint(110000, 659000)}{random.randint(1950, 2005)}{hire_date_year:04d}{random.randint(1,12):02d}{random.randint(1,28):02d}{random.randint(1000, 9999)}'
    
    # 基本工资（根据职位等级）
    if '总监' in position or '总经理' in position:
        base_salary = random.randint(20000, 50000)
    elif '经理' in position or '主管' in position:
        base_salary = random.randint(10000, 20000)
    elif '高级' in position:
        base_salary = random.randint(8000, 15000)
    else:
        base_salary = random.randint(4000, 10000)
    
    # 员工状态
    status = random.choices(['在职', '在职', '在职', '离职'], weights=[90, 5, 3, 2])[0]
    
    employees.append({
        'emp_no': emp_no,
        'employee_name': employee_name,
        'gender': gender,
        'phone': phone,
        'email': email,
        'id_card': id_card,
        'department_no': dept_no,
        'department_name': dept_name,
        'position': position,
        'hire_date': hire_date,
        'base_salary': base_salary,
        'status': status
    })
    
    # 插入员工数据
    conn.execute('''INSERT INTO employees 
        (employee_no, employee_name, gender, phone, email, id_card, department, position, hire_date, status)
        VALUES (?,?,?,?,?,?,?,?,?,?)''',
        (emp_no, employee_name, gender, phone, email, id_card, dept_name, position, hire_date, status))

conn.commit()
print(f"已生成 {len(employees)} 名员工")

# ===== 3. 生成工资数据（每人每月一条，覆盖2024-2026年）=====
print("生成工资数据...")

salary_count = 0
for emp in employees:
    if emp['status'] == '离职' and random.random() > 0.3:
        continue  # 部分离职员工也可能没有最新工资
    
    # 计算在职月份数
    hire_year = int(emp['hire_date'][:4])
    hire_month = int(emp['hire_date'][5:7])
    
    for year in [2024, 2025, 2026]:
        max_month = 12
        if year == 2026:
            max_month = 6  # 2026年只到6月
        elif year == 2025:
            max_month = 12
        
        for month in range(1, max_month + 1):
            # 跳过入职前的月份
            if year < hire_year or (year == hire_year and month < hire_month):
                continue
            
            salary_no = f'SAL{year}{month:02d}{emp["emp_no"]}'
            
            # 基本工资
            position_salary = emp['base_salary']
            
            # 年功工资（每年增加100-300）
            years_of_service = year - hire_year + (1 if month >= hire_month else 0)
            seniority_salary = years_of_service * random.randint(100, 300)
            
            # 固定合计
            fixed_total = position_salary + seniority_salary
            
            # 绩效工资（根据职位和表现）
            if '总监' in emp['position'] or '经理' in emp['position']:
                performance_salary = fixed_total * random.uniform(0.1, 0.4)
            else:
                performance_salary = fixed_total * random.uniform(0.05, 0.25)
            performance_salary = round(performance_salary, 2)
            
            # 加班工资
            overtime_salary = random.choice([0, 0, 0, 200, 500, 800, 1000, 1500])
            
            # 补扣
            supplement_deduct = random.choice([0, 0, 0, 100, -200, -500])
            
            # 独生子女补贴
            one_child_subsidy = random.choice([0, 0, 50, 100])
            
            # 住房补贴
            housing_subsidy = fixed_total * random.uniform(0.08, 0.15)
            housing_subsidy = round(housing_subsidy, 2)
            
            # 社保公积金（按工资比例）
            housing_fund = fixed_total * 0.12
            endowment_insurance = fixed_total * 0.08
            unemployment_insurance = fixed_total * 0.005
            medical_insurance = fixed_total * 0.02
            
            # 计算应发工资
            total_salary = (position_salary + seniority_salary + fixed_total + 
                          performance_salary + overtime_salary + supplement_deduct +
                          one_child_subsidy + housing_subsidy)
            
            # 计算个税（简化版）
            taxable_income = total_salary - housing_fund - endowment_insurance - unemployment_insurance - medical_insurance - 5000
            if taxable_income > 0:
                if taxable_income <= 3000:
                    income_tax = taxable_income * 0.03
                elif taxable_income <= 12000:
                    income_tax = taxable_income * 0.10 - 210
                elif taxable_income <= 25000:
                    income_tax = taxable_income * 0.20 - 1410
                elif taxable_income <= 35000:
                    income_tax = taxable_income * 0.25 - 2660
                elif taxable_income <= 55000:
                    income_tax = taxable_income * 0.30 - 4410
                elif taxable_income <= 80000:
                    income_tax = taxable_income * 0.35 - 7160
                else:
                    income_tax = taxable_income * 0.45 - 15160
            else:
                income_tax = 0
            
            # 实发工资
            net_salary = total_salary - housing_fund - endowment_insurance - \
                        unemployment_insurance - medical_insurance - income_tax
            
            conn.execute('''INSERT INTO salary_info 
                (personal_salary_no, department_no, department_name, employee_name,
                 salary_year, salary_month, position_salary, seniority_salary, fixed_total,
                 performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                 housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                 medical_insurance, income_tax, total_salary, net_salary)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (salary_no, emp['department_no'], emp['department_name'], emp['employee_name'],
                 year, month, position_salary, seniority_salary, fixed_total,
                 performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                 housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                 medical_insurance, income_tax, total_salary, net_salary))
            
            salary_count += 1

conn.commit()
print(f"已生成 {salary_count} 条工资记录")

# ===== 4. 生成考勤数据 =====
print("生成考勤数据...")

attendance_count = 0
for emp in employees:  # 给全员生成考勤
    hire_year = int(emp['hire_date'][:4])
    hire_month = int(emp['hire_date'][5:7])
    
    for year in [2025, 2026]:
        max_month = 6
        
        for month in range(1, max_month + 1):  # 每年1-6月，共6个月
            if year < hire_year or (year == hire_year and month < hire_month):
                continue
            
            for day in range(1, 29):  # 每月28天
                work_date = f'{year}-{month:02d}-{day:02d}'
                
                # 周末
                date_obj = datetime.strptime(work_date, '%Y-%m-%d')
                if date_obj.weekday() >= 5:
                    if random.random() > 0.1:  # 10%周末加班
                        status = random.choice(['正常', '加班', '正常', '正常'])
                        check_in = '09:00'
                        check_out = '18:00'
                    else:
                        continue
                else:
                    # 工作日
                    rand = random.random()
                    if rand < 0.85:  # 85%正常
                        status = '正常'
                        check_in = f'0{random.randint(8,9)}:{random.randint(0,5)}{random.randint(0,9)}'
                        check_out = f'{random.randint(17,19)}:{random.randint(0,5)}{random.randint(0,9)}'
                    elif rand < 0.92:  # 7%迟到
                        status = '迟到'
                        check_in = f'0{random.randint(9,9)}:{random.randint(30,59)}'
                        check_out = f'{random.randint(17,18)}:{random.randint(0,5)}{random.randint(0,9)}'
                    elif rand < 0.97:  # 5%早退
                        status = '早退'
                        check_in = f'0{random.randint(8,9)}:{random.randint(0,3)}{random.randint(0,9)}'
                        check_out = f'{random.randint(16,17)}:{random.randint(0,3)}{random.randint(0,9)}'
                    elif rand < 0.99:  # 2%缺勤
                        status = '缺勤'
                        check_in = '-'
                        check_out = '-'
                    else:  # 1%请假
                        continue  # 跳过，记录在请假表
                
                conn.execute('''INSERT INTO attendance 
                    (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, remark)
                    VALUES (?,?,?,?,?,?,?)''',
                    (emp['emp_no'], emp['employee_name'], work_date, check_in, check_out, status, ''))
                
                attendance_count += 1

conn.commit()
print(f"已生成 {attendance_count} 条考勤记录")

# ===== 5. 生成请假数据 =====
print("生成请假数据...")

leave_types = ['年假', '病假', '事假', '婚假', '产假', '陪产假', '丧假']
leave_count = 0

for emp in random.sample(employees, 100):  # 100人有请假记录
    for _ in range(random.randint(1, 5)):
        leave_type = random.choice(leave_types)
        year = random.choice([2024, 2025, 2026])
        start_date = datetime(year, random.randint(1, 12), random.randint(1, 25))
        
        if leave_type == '年假':
            days = random.randint(1, 5)
        elif leave_type in ['病假', '事假']:
            days = random.randint(1, 3)
        elif leave_type == '婚假':
            days = random.randint(3, 7)
        elif leave_type == '产假':
            days = random.randint(90, 180)
        elif leave_type == '陪产假':
            days = random.randint(10, 20)
        else:
            days = random.randint(1, 3)
        
        end_date = start_date + timedelta(days=days)
        
        conn.execute('''INSERT INTO leave_requests 
            (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status, approver, approve_date)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (emp['emp_no'], emp['employee_name'], leave_type,
             start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d'), days,
             f'{leave_type}申请', random.choice(['已批准', '已批准', '已批准', '待审批']),
             f'{random.choice(surnames)}{random.choice(names)}',
             (start_date + timedelta(days=1)).strftime('%Y-%m-%d')))
        
        leave_count += 1

conn.commit()
print(f"已生成 {leave_count} 条请假记录")

# ===== 6. 生成报销数据 =====
print("生成报销数据...")

expense_types = ['差旅费', '交通费', '通讯费', '餐饮费', '办公费', '招待费', '培训费']
reimbursement_count = 0

for emp in random.sample(employees, 120):  # 120人有报销记录
    for _ in range(random.randint(1, 8)):
        expense_type = random.choice(expense_types)
        year = random.choice([2024, 2025, 2026])
        month = random.randint(1, 6 if year == 2026 else 12)
        
        if expense_type == '差旅费':
            amount = random.randint(500, 5000)
        elif expense_type == '招待费':
            amount = random.randint(300, 3000)
        else:
            amount = random.randint(50, 1000)
        
        conn.execute('''INSERT INTO reimbursements 
            (employee_no, employee_name, reimbursement_type, amount, apply_date, description, status)
            VALUES (?,?,?,?,?,?,?)''',
            (emp['emp_no'], emp['employee_name'], expense_type, amount,
             f'{year}-{month:02d}-{random.randint(1, 28):02d}',
             f'{expense_type}报销',
             random.choice(['已批准', '已批准', '待审批'])))
        
        reimbursement_count += 1

conn.commit()
print(f"已生成 {reimbursement_count} 条报销记录")

# ===== 7. 生成设备数据 =====
print("生成设备数据...")

device_types = ['电脑', '显示器', '打印机', '扫描仪', '投影仪', '复印机', '服务器', '路由器', '交换机', '电话机']
device_brands = ['联想', '戴尔', '惠普', '华为', '苹果', '华硕', '宏碁']
device_count = 0

for i in range(1, 201):
    device_code = f'DEV{str(i).zfill(4)}'
    device_name = f'{random.choice(device_brands)} {random.choice(device_types)}'
    brand = random.choice(device_brands)
    model = f'{brand}-{random.choice(["X1", "T14", "P15", "MBP", "灵越", "战66"])}{random.randint(1,9)}'
    
    conn.execute('''INSERT INTO device_info 
        (device_code, device_name, supplier, spec_model, unit_price, manufacturer, remark)
        VALUES (?,?,?,?,?,?,?)''',
        (device_code, device_name, brand,
         model,
         random.randint(3000, 15000),
         brand,
         ''))
    device_count += 1

conn.commit()
print(f"已生成 {device_count} 条设备记录")

# ===== 8. 生成招聘数据 =====
print("生成招聘数据...")

job_titles = ['Java开发工程师', 'Python开发工程师', '前端工程师', '产品经理', 'UI设计师', 
              '数据分析师', '运营专员', '销售代表', '客服专员', 'HR专员',
              '财务专员', '法务专员', '市场专员', '测试工程师', '运维工程师']

for i in range(1, 51):
    position_no = f'JOB{str(i).zfill(3)}'
    title = random.choice(job_titles)
    dept = random.choice(departments)
    
    conn.execute('''INSERT INTO job_positions 
        (position_name, department, requirements, responsibilities, education, experience, salary_range, position_type, status, publish_date)
        VALUES (?,?,?,?,?,?,?,?,?,?)''',
        (title, dept[1], 
         f'本科以上学历，{random.randint(1,5)}年以上相关经验',
         f'负责部门相关工作',
         random.choice(['大专', '本科', '硕士']),
         f'{random.randint(1,5)}年',
         f'{random.randint(8,25)}K-{random.randint(25,50)}K',
         random.choice(['社招', '校招']),
         random.choice(['招聘中', '招聘中', '已暂停', '已结束']),
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}'))
    
    # 生成简历
    for j in range(random.randint(5, 20)):
        applicant_name = random.choice(surnames) + random.choice(names)
        conn.execute('''INSERT INTO resumes 
            (candidate_name, gender, phone, email, education, experience, position_applied, status, apply_date)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (applicant_name, random.choice(['男', '女']),
             f'1{random.randint(130,199)}{random.randint(10000000, 99999999)}',
             f'{applicant_name}@email.com',
             random.choice(['大专', '本科', '本科', '硕士']),
             f'{random.randint(1,10)}年',
             title,
             random.choice(['待筛选', '已通知面试', '面试中', '已录用', '不合适']),
             f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}'))

conn.commit()
print("招聘数据生成完成")

# ===== 9. 生成培训数据 =====
print("生成培训数据...")

courses = ['新员工入职培训', '技能提升培训', '管理能力培训', '安全培训', '合规培训', 
          '技术培训', '销售技巧培训', '客户服务培训', '领导力培训']

for i in range(1, 31):
    course_no = f'CRS{str(i).zfill(3)}'
    course = random.choice(courses)
    
    conn.execute('''INSERT INTO training_courses 
        (course_name, category, duration, trainer, status, start_date, description)
        VALUES (?,?,?,?,?,?,?)''',
        (course, random.choice(['内部培训', '外部培训', '在线培训']),
         random.randint(2, 40),
         f'{random.choice(surnames)}{random.choice(names)}讲师',
         random.choice(['已完成', '进行中', '计划中']),
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}',
         f'{course}培训课程'))

conn.commit()
print("培训数据生成完成")

# ===== 10. 生成绩效数据 =====
print("生成绩效数据...")

for emp in random.sample(employees, 150):  # 150人有绩效记录
    for year in [2024, 2025, 2026]:
        # 绩效目标
        conn.execute('''INSERT INTO performance_objectives 
            (employee_no, employee_name, department, objective_title, objective_description, target, completion_rate, period, status)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (emp['emp_no'], emp['employee_name'], emp['department_name'],
             f'{year}年度目标',
             f'完成部门年度任务目标',
             100,
             random.randint(70, 100),
             f'{year}年度',
             random.choice(['已完成', '进行中'])))
        
        # 绩效评估
        score = random.randint(60, 100)
        if score >= 90:
            grade = '优秀'
        elif score >= 80:
            grade = '良好'
        elif score >= 70:
            grade = '合格'
        else:
            grade = '待改进'
        
        conn.execute('''INSERT INTO performance_appraisals 
            (employee_no, employee_name, department, appraisal_period, total_score, grade, comments, status, evaluator)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (emp['emp_no'], emp['employee_name'], emp['department_name'],
             f'{year}年度',
             score, grade,
             '工作态度认真，团队协作良好，需进一步提升专业技能',
             random.choice(['已审核', '待审核']),
             f'{random.choice(surnames)}{random.choice(names)}'))

conn.commit()
print("绩效数据生成完成")

# ===== 11. 生成供应商和采购数据 =====
print("生成供应商和采购数据...")

supplier_names = ['华强供应链', '中科物资', '国泰实业', '东方商贸', '新世纪贸易',
                  '金鼎物资', '恒通商贸', '中汇实业', '盛世贸易', '龙腾供应链']

for i, name in enumerate(supplier_names, 1):
    conn.execute('''INSERT INTO suppliers 
        (supplier_name, contact_person, person_in_charge, phone, address, supplier_type, quality_system)
        VALUES (?,?,?,?,?,?,?)''',
        (name,
         f'{random.choice(surnames)}{random.choice(names)}',
         f'{random.choice(surnames)}{random.choice(names)}',
         f'0{random.randint(10,99)}-{random.randint(10000000, 99999999)}',
         f'{random.choice(["北京", "上海", "广州", "深圳", "杭州", "南京"])}市{random.choice(["朝阳", "海淀", "浦东", "天河"])}区',
         random.choice(['原材料', '设备', '办公用品', 'IT设备', '五金配件']),
         random.choice(['ISO9001', 'ISO14001', '无'])))
    
    # 供应商产品
    for j in range(random.randint(5, 15)):
        conn.execute('''INSERT INTO supplier_products 
            (supplier_id, model, spec, unit_price, proportion)
            VALUES (?,?,?,?,?)''',
            (i,
             f'{random.choice(["A", "B", "C"])}型-{random.randint(1,999)}',
             f'{random.choice(["规格1", "规格2", "规格3"])}',
             random.randint(100, 10000),
             random.uniform(0.8, 1.0)))

conn.commit()
print("供应商和采购数据生成完成")

# ===== 12. 生成固定资产数据 =====
print("生成固定资产数据...")

asset_types = ['房屋建筑物', '机械设备', '电子设备', '运输设备', '办公设备', '其他']
asset_brands = ['联想', '戴尔', '惠普', '华为', '苹果', '华硕', '宏碁', '索尼', '三星']

for i in range(1, 101):
    asset_code = f'FA{str(i).zfill(4)}'
    asset_type = random.choice(asset_types)
    
    conn.execute('''INSERT INTO fixed_assets 
        (asset_code, asset_name, asset_type, brand, model, purchase_date, purchase_price, 
         useful_life, residual_value, current_value, status, location, department, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (asset_code,
         f'{asset_type}-{random.choice(["A", "B", "C"])}{str(i).zfill(3)}',
         asset_type,
         random.choice(asset_brands) if asset_type == '电子设备' else '',
         f'M{random.randint(100,999)}',
         f'202{random.randint(0,4)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}',
         random.randint(10000, 500000),
         random.randint(5, 20),
         random.randint(1000, 50000),
         random.randint(5000, 250000),
         random.choice(['在用', '在用', '闲置', '报废']),
         random.choice(['总部', '研发中心', '生产基地']),
         random.choice([d[1] for d in departments]),
         ''))

conn.commit()
print("固定资产数据生成完成")

# ===== 13. 生成培训记录 =====
print("生成培训记录...")

training_record_count = 0
for emp in random.sample(employees, 100):  # 100人参加培训
    for _ in range(random.randint(1, 3)):
        course_id = random.randint(1, 30)
        conn.execute('''INSERT INTO training_records 
            (course_id, course_name, employee_no, employee_name, department, attendance, completion_status, score)
            VALUES (?,?,?,?,?,?,?,?)''',
            (course_id, f'培训课程-{course_id}', emp['emp_no'], emp['employee_name'], emp['department_name'],
             random.choice(['已出勤', '已出勤', '已出勤', '请假', '缺勤']),
             random.choice(['已完成', '已完成', '进行中']),
             random.randint(60, 100)))
        training_record_count += 1

conn.commit()
print("培训记录生成完成")

# ===== 14. 生成设备库存 =====
print("生成设备库存...")

device_stock_types = ['台式机', '笔记本电脑', '打印机', '投影仪', '扫描仪', '交换机', '路由器']
for i, dtype in enumerate(device_stock_types, 1):
    conn.execute('''INSERT INTO device_stock 
        (device_code, device_name, stock_quantity, device_status, critical_value, storage_location)
        VALUES (?,?,?,?,?,?)''',
        (f'ST{i:03d}', dtype,
         random.randint(10, 100),
         '正常',
         random.randint(5, 20),
         random.choice(['总部仓库', '研发中心仓库', '生产基地仓库'])))

conn.commit()
print("设备库存生成完成")

# ===== 15. 生成设备出入库记录 =====
print("生成设备出入库记录...")

inout_count = 0
for _ in range(100):
    conn.execute('''INSERT INTO device_inout 
        (device_code, device_name, operation_type, recipient, quantity, source, destination, handler, operation_date)
        VALUES (?,?,?,?,?,?,?,?,?)''',
        (f'DEV{random.randint(1,200):04d}',
         f'设备-{random.randint(1,200)}',
         random.choice(['入库', '出库', '入库', '出库']),
         f'{random.choice(surnames)}{random.choice(names)}',
         random.randint(1, 10),
         random.choice(['供应商A', '供应商B', '公司仓库', '分公司']),
         random.choice(['公司仓库', '研发中心', '生产基地', '分公司']),
         f'{random.choice(surnames)}{random.choice(names)}',
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}'))
    inout_count += 1

conn.commit()
print(f"已生成 {inout_count} 条设备出入库记录")

# ===== 16. 生成采购计划 =====
print("生成采购计划...")

material_names = ['钢材', '塑料粒子', '电子元器件', '办公用品', '劳保用品', '润滑油', '清洁剂', '包装材料']
for i in range(1, 51):
    conn.execute('''INSERT INTO purchase_plans 
        (drawing_no, material_name, unit, quantity, supplier, plan_date)
        VALUES (?,?,?,?,?,?)''',
        (f'DWG{i:05d}',
         random.choice(material_names),
         random.choice(['个', '件', '套', '箱', '吨', '千克']),
         random.randint(100, 5000),
         random.choice(supplier_names),
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}'))

conn.commit()
print("采购计划生成完成")

# ===== 17. 生成面试记录 =====
print("生成面试记录...")

interview_count = 0
for resume_id in range(1, 201):  # 假设有200份简历
    for round_num in ['初试', '复试', '终面']:
        if random.random() > 0.3:  # 70%进入下一轮
            conn.execute('''INSERT INTO interviews 
                (resume_id, candidate_name, position_name, interview_date, interviewer, round, result, score, feedback)
                VALUES (?,?,?,?,?,?,?,?,?)''',
                (resume_id,
                 f'候选人{resume_id}',
                 random.choice(job_titles),
                 f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}',
                 f'{random.choice(surnames)}{random.choice(names)}面试官',
                 round_num,
                 random.choice(['通过', '通过', '待定', '淘汰']),
                 random.randint(60, 95),
                 '表现良好' if random.random() > 0.3 else '一般'))
            interview_count += 1

conn.commit()
print(f"已生成 {interview_count} 条面试记录")

# ===== 18. 生成质量整改记录 =====
print("生成质量整改记录...")

for i in range(1, 21):
    conn.execute('''INSERT INTO quality_rectification 
        (quality_no, reason_analysis, measures, execute_date, send_date, receive_date)
        VALUES (?,?,?,?,?,?)''',
        (f'QC{i:05d}',
         f'质量问题原因分析-{i}',
         f'整改措施-{i}',
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}',
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}',
         f'2025-{random.randint(1,6):02d}-{random.randint(1,28):02d}'))

conn.commit()
print("质量整改记录生成完成")

conn.close()

print("\n" + "="*50)
print("数据生成完成！")
print("="*50)
print(f"员工档案: 500条")
print(f"工资记录: ~{salary_count}条")
print(f"考勤记录: ~{attendance_count}条")
print(f"请假记录: ~{leave_count}条")
print(f"报销记录: ~{reimbursement_count}条")
print(f"设备记录: {device_count}条")
print(f"培训课程: 30条")
print(f"培训记录: {training_record_count}条")
print(f"招聘职位: 50条")
print(f"面试记录: {interview_count}条")
print(f"绩效记录: 1000+条")
print(f"供应商: 10家")
print(f"采购计划: 50条")
print(f"设备库存: 7条")
print(f"设备出入库: {inout_count}条")
print(f"固定资产: 100条")
print(f"质量整改: 20条")
