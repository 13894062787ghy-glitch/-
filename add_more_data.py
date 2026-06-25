import sqlite3
from datetime import datetime, timedelta
import random

conn = sqlite3.connect('management.db')
cur = conn.cursor()

# 获取员工列表
employees = cur.execute('SELECT id, employee_no, employee_name, department FROM employees').fetchall()
print(f"员工数量: {len(employees)}")

# 1. 添加更多工资记录（多个月份）
print("\n添加工资数据...")
months = [(2024, 1), (2024, 2), (2024, 3), (2024, 4), (2024, 5), (2024, 6), (2024, 7), (2024, 8), (2024, 9), (2024, 10), (2024, 11), (2024, 12), (2025, 1), (2025, 2), (2025, 3), (2025, 4), (2025, 5)]
base_salaries = {'技术部': 8000, '销售部': 6500, '财务部': 7000, '人力资源部': 6000, '生产部': 5500, '管理部': 12000, '采购部': 6200, '质检部': 5800}

for emp in employees:
    emp_id, emp_no, emp_name, dept = emp
    base = base_salaries.get(dept, 6000)

    for year, month in months:
        # 检查是否已存在
        exists = cur.execute('SELECT id FROM salary_info WHERE personal_salary_no=? AND salary_year=? AND salary_month=?',
                           (emp_no, year, month)).fetchone()
        if exists:
            continue

        position_salary = base * 0.6
        seniority_salary = min(base * 0.1, 500)
        performance_salary = base * random.uniform(0.15, 0.25)
        overtime_salary = random.choice([0, 100, 200, 300]) if random.random() > 0.7 else 0
        supplement_deduct = random.choice([0, -50, -100]) if random.random() > 0.8 else 0
        one_child_subsidy = 0
        housing_subsidy = 300

        housing_fund = base * 0.08
        endowment_insurance = base * 0.08
        unemployment_insurance = base * 0.005
        medical_insurance = base * 0.02
        income_tax = max(0, (base - 5000) * 0.03)

        fixed_total = position_salary + seniority_salary
        total_salary = fixed_total + performance_salary + overtime_salary + supplement_deduct + one_child_subsidy + housing_subsidy
        deduct = housing_fund + endowment_insurance + unemployment_insurance + medical_insurance + income_tax
        net_salary = total_salary - deduct

        cur.execute('''INSERT INTO salary_info
            (personal_salary_no, department_no, department_name, employee_name,
            salary_year, salary_month, position_salary, seniority_salary, fixed_total,
            performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
            housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
            medical_insurance, income_tax, total_salary, net_salary)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            emp_no, 'D001', dept, emp_name, year, month,
            round(position_salary, 2), round(seniority_salary, 2), round(fixed_total, 2),
            round(performance_salary, 2), overtime_salary, supplement_deduct, one_child_subsidy,
            housing_subsidy, round(housing_fund, 2), round(endowment_insurance, 2),
            round(unemployment_insurance, 2), round(medical_insurance, 2), round(income_tax, 2),
            round(total_salary, 2), round(net_salary, 2)
        ))

print(f"工资数据添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM salary_info').fetchone()[0]} 条")

# 2. 添加更多考勤记录
print("\n添加考勤数据...")
statuses = ['正常', '正常', '正常', '正常', '迟到', '早退', '正常', '正常']
start_date = datetime(2024, 1, 1)

for emp in employees:
    emp_id, emp_no, emp_name, dept = emp

    for i in range(365):  # 一年数据
        date = start_date + timedelta(days=i)
        date_str = date.strftime('%Y-%m-%d')

        # 检查是否已存在
        exists = cur.execute('SELECT id FROM attendance WHERE employee_no=? AND attendance_date=?',
                           (emp_no, date_str)).fetchone()
        if exists:
            continue

        status = random.choice(statuses)
        late = random.randint(0, 30) if status == '迟到' else 0
        early = random.randint(0, 20) if status == '早退' else 0
        overtime = random.choice([0, 1, 2, 3]) if random.random() > 0.8 else 0

        check_in = f"{8 + random.randint(0, 1)}:{random.randint(0, 59):02d}"
        check_out = f"{17 + random.randint(0, 2)}:{random.randint(0, 59):02d}"

        cur.execute('''INSERT INTO attendance
            (employee_no, employee_name, attendance_date, check_in_time, check_out_time,
            status, late_minutes, early_minutes, overtime_hours)
            VALUES (?,?,?,?,?,?,?,?,?)''', (
            emp_no, emp_name, date_str, check_in, check_out,
            status, late, early, overtime
        ))

print(f"考勤数据添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM attendance').fetchone()[0]} 条")

# 3. 添加更多请假记录
print("\n添加请假数据...")
leave_types = ['年假', '病假', '事假', '婚假', '产假', '陪产假']

for emp in employees[:6]:  # 前6个员工
    emp_id, emp_no, emp_name, dept = emp

    for _ in range(random.randint(2, 5)):
        leave_type = random.choice(leave_types)
        days = random.randint(1, 5) if leave_type in ['年假', '病假', '事假'] else random.randint(3, 15)
        start = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 730))
        end = start + timedelta(days=days)

        status = random.choice(['待审批', '已批准', '已批准', '已批准', '已拒绝'])

        cur.execute('''INSERT INTO leave_requests
            (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status)
            VALUES (?,?,?,?,?,?,?,?)''', (
            emp_no, emp_name, leave_type,
            start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d'),
            days, f'{leave_type}申请', status
        ))

print(f"请假数据添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM leave_requests').fetchone()[0]} 条")

# 4. 添加更多报销记录
print("\n添加报销数据...")
reimb_types = ['差旅费', '交通费', '餐饮费', '办公用品', '通讯费', '招待费', '培训费']

for emp in employees[:6]:
    emp_id, emp_no, emp_name, dept = emp

    for _ in range(random.randint(3, 8)):
        reimb_type = random.choice(reimb_types)
        amount = random.randint(100, 5000)
        date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 730))
        status = random.choice(['待审批', '已批准', '已批准', '已批准'])

        cur.execute('''INSERT INTO reimbursements
            (employee_no, employee_name, reimbursement_type, amount, apply_date, description, status)
            VALUES (?,?,?,?,?,?,?)''', (
            emp_no, emp_name, reimb_type, amount,
            date.strftime('%Y-%m-%d'), f'{reimb_type}报销', status
        ))

print(f"报销数据添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM reimbursements').fetchone()[0]} 条")

# 5. 添加更多设备信息
print("\n添加设备信息...")
devices = [
    ('DEV007', '超声波清洗机', '华东设备厂', 'USC-500', 15000, '上海超声设备'),
    ('DEV008', '焊接机器人', 'ABB中国', 'IRB 2600', 120000, 'ABB机器人'),
    ('DEV009', '自动装配线', '西门子中国', 'SMT-2000', 250000, '西门子中国'),
    ('DEV010', '质量检测仪', '海克斯康', 'Global S', 80000, '海克斯康测量'),
    ('DEV011', '空压机', '阿特拉斯', 'GA37', 45000, '阿特拉斯科普柯'),
    ('DEV012', '叉车', '林德叉车', 'L12', 55000, '林德物料搬运'),
    ('DEV013', '行车', '德马格', 'KBK 200', 38000, '德马格起重'),
    ('DEV014', '变压器', '西门子能源', '3AC', 68000, '西门子能源'),
]

for dev in devices:
    cur.execute('''INSERT INTO device_info
        (device_code, device_name, supplier, spec_model, unit_price, manufacturer)
        VALUES (?,?,?,?,?,?)''', dev)

print(f"设备信息添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM device_info').fetchone()[0]} 条")

# 6. 更新设备库存
print("\n更新设备库存...")
for code, name, _, _, _, _ in devices:
    exists = cur.execute('SELECT id FROM device_stock WHERE device_code=?', (code,)).fetchone()
    if not exists:
        cur.execute('''INSERT INTO device_stock
            (device_code, device_name, stock_quantity, device_status, critical_value, storage_location)
            VALUES (?,?,?,?,?,?)''', (
            code, name, random.randint(1, 5), '正常', 1, f'{random.choice(["A车间", "B车间", "C车间"])}-{random.randint(1,10)}工位'
        ))

print(f"设备库存添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM device_stock').fetchone()[0]} 条")

# 7. 添加更多供应商产品
print("\n添加供应商产品...")
products = [
    ('轴承', 'CH-001', '深沟球', '6200', 15.5, 0.3),
    ('螺栓', 'BL-002', '六角螺栓', 'M10x30', 2.8, 0.5),
    ('密封圈', 'SL-003', 'O型圈', '25x3.1', 1.2, 0.2),
    ('润滑油', 'RY-004', '全合成', '5W-40', 45.0, 0.1),
    ('电线', 'DX-005', '铜芯', '2.5mm²', 3.5, 0.8),
    ('开关', 'KG-006', '空气开关', '63A', 28.0, 0.3),
]

suppliers = cur.execute('SELECT id FROM suppliers LIMIT 3').fetchall()
for i, prod in enumerate(products):
    supplier_id = suppliers[i % len(suppliers)][0]
    cur.execute('''INSERT INTO supplier_products
        (supplier_id, drawing_no, model, spec, unit_price, proportion)
        VALUES (?,?,?,?,?,?)''', (supplier_id, prod[1], prod[2], prod[3], prod[4], prod[5]))

print(f"供应商产品添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM supplier_products').fetchone()[0]} 条")

# 8. 添加更多采购计划
print("\n添加采购计划...")
materials = [
    ('图001', '钢材', '吨', 50, '宝钢集团'),
    ('图002', '铝材', '吨', 30, '南山铝业'),
    ('图003', '塑料粒子', '吨', 20, '中石化'),
    ('图004', '铜线', '千米', 100, '金龙铜业'),
    ('图005', '油漆', '桶', 200, '立邦涂料'),
]

for mat in materials:
    date = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 180))
    cur.execute('''INSERT INTO purchase_plans
        (drawing_no, material_name, unit, quantity, supplier, plan_date)
        VALUES (?,?,?,?,?,?)''', (*mat, date.strftime('%Y-%m-%d')))

print(f"采购计划添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM purchase_plans').fetchone()[0]} 条")

# 9. 添加更多合同
print("\n添加合同...")
contracts = [
    ('HT2024001', '年度采购框架协议', '宝钢集团', 500000),
    ('HT2024002', '设备采购合同', 'ABB机器人', 360000),
    ('HT2024003', '原材料供应合同', '南山铝业', 280000),
    ('HT2024004', '服务外包协议', '德勤咨询', 150000),
    ('HT2024005', '软件许可合同', '西门子中国', 200000),
]

for con in contracts:
    date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 365))
    cur.execute('''INSERT INTO product_contracts
        (contract_no, contract_terms, supplier, total_amount, sign_date)
        VALUES (?,?,?,?,?)''', (*con, date.strftime('%Y-%m-%d')))

print(f"合同添加完成，当前共 {cur.execute('SELECT COUNT(*) FROM product_contracts').fetchone()[0]} 条")

conn.commit()
print("\n所有数据添加完成！")
conn.close()
