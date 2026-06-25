import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()
today = datetime.date.today().strftime('%Y-%m-%d')

print('正在恢复所有旧模块数据...')

# ========== 1. 员工档案 ==========
print('\n1. 填充员工档案数据...')
employees = [
    ('EMP001', '张三', '男', '1990-05-15', '13800138001', 'zhangsan@company.com', '110101199005150001', '技术部', '软件工程师', '2020-03-15', '在职', '本科', '北京市朝阳区', '张父', '13900139001', ''),
    ('EMP002', '李四', '男', '1988-08-20', '13800138002', 'lisi@company.com', '110101198808200002', '财务部', '会计', '2019-06-01', '在职', '本科', '北京市海淀区', '李母', '13900139002', ''),
    ('EMP003', '王五', '男', '1985-12-10', '13800138003', 'wangwu@company.com', '110101198512100003', '人力资源部', '人事经理', '2018-01-10', '在职', '硕士', '北京市西城区', '王父', '13900139003', ''),
    ('EMP004', '赵六', '男', '1992-03-25', '13800138004', 'zhaoliu@company.com', '110101199203250004', '采购部', '采购员', '2021-07-20', '在职', '大专', '北京市东城区', '赵父', '13900139004', ''),
    ('EMP005', '孙七', '女', '1995-07-08', '13800138005', 'sunqi@company.com', '110101199507080005', '生产部', '生产主管', '2020-09-01', '在职', '本科', '北京市丰台区', '孙母', '13900139005', ''),
    ('EMP006', '周八', '男', '1987-11-18', '13800138006', 'zhouba@company.com', '110101198711180006', '采购部', '采购经理', '2017-04-15', '在职', '本科', '北京市石景山区', '周父', '13900139006', ''),
    ('EMP007', '吴九', '男', '1993-02-14', '13800138007', 'wujiu@company.com', '110101199302140007', '质量部', '质检员', '2021-11-01', '在职', '大专', '北京市通州区', '吴父', '13900139007', ''),
    ('EMP008', '郑十', '女', '1996-09-30', '13800138008', 'zhengshi@company.com', '110101199609300008', '采购部', '采购员', '2022-02-20', '在职', '本科', '北京市顺义区', '郑母', '13900139008', ''),
]
for emp in employees:
    cur.execute('''INSERT INTO employees 
        (employee_no, employee_name, gender, birth_date, phone, email, id_card, 
         department, position, hire_date, status, education, address, 
         emergency_contact, emergency_phone, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', emp)
print(f'   已添加 {len(employees)} 名员工')

# ========== 2. 工资管理 ==========
print('\n2. 填充工资数据...')
salary_data = [
    ('SAL001', 'DEP001', '技术部', '张三', 2026, 6, 12000, 1500, 13500, 3000, 500, 0, 100, 800, 1500, 1200, 300, 600, 450, 17000, 12950),
    ('SAL002', 'DEP002', '财务部', '李四', 2026, 6, 10000, 1200, 11200, 2000, 0, 0, 100, 700, 1200, 1000, 250, 500, 300, 13200, 9950),
    ('SAL003', 'DEP003', '人力资源部', '王五', 2026, 6, 15000, 2000, 17000, 4000, 0, 0, 100, 1000, 1800, 1500, 400, 750, 800, 21000, 15550),
    ('SAL004', 'DEP004', '采购部', '赵六', 2026, 6, 9000, 1000, 10000, 2500, 300, 0, 100, 600, 1100, 900, 220, 450, 280, 12800, 9850),
    ('SAL005', 'DEP005', '生产部', '孙七', 2026, 6, 11000, 1300, 12300, 3500, 800, 0, 100, 750, 1300, 1100, 280, 550, 500, 17600, 13870),
    ('SAL006', 'DEP004', '采购部', '周八', 2026, 6, 14000, 1800, 15800, 3800, 0, 0, 100, 900, 1700, 1400, 350, 700, 700, 19600, 14750),
    ('SAL007', 'DEP006', '质量部', '吴九', 2026, 6, 8500, 900, 9400, 1800, 200, 0, 100, 550, 1000, 850, 200, 425, 200, 11400, 8725),
    ('SAL008', 'DEP004', '采购部', '郑十', 2026, 6, 8000, 800, 8800, 1500, 0, 0, 100, 500, 950, 800, 190, 400, 150, 10300, 7810),
]
for sal in salary_data:
    cur.execute('''INSERT INTO salary_info 
        (personal_salary_no, department_no, department_name, employee_name, salary_year, salary_month,
         position_salary, seniority_salary, fixed_total, performance_salary, overtime_salary,
         supplement_deduct, one_child_subsidy, housing_subsidy, housing_fund, endowment_insurance,
         unemployment_insurance, medical_insurance, income_tax, total_salary, net_salary)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', sal)
print(f'   已添加 {len(salary_data)} 条工资记录')

# ========== 3. 考勤管理 ==========
print('\n3. 填充考勤数据...')
attendance_count = 0
for i in range(8):
    emp_no = f'EMP00{i+1}'
    emp_name = employees[i][1]
    for day_offset in range(10):
        date = (datetime.date.today() - datetime.timedelta(days=day_offset)).strftime('%Y-%m-%d')
        weekday = (datetime.date.today() - datetime.timedelta(days=day_offset)).weekday()
        if weekday >= 5:
            continue
        status = '正常'
        late_minutes = 0
        early_minutes = 0
        overtime_hours = 0
        check_in = '08:30'
        check_out = '17:30'
        if day_offset % 5 == 0 and day_offset > 0:
            status = '迟到'
            late_minutes = 30
            check_in = '09:00'
        elif day_offset % 4 == 0 and day_offset > 0:
            overtime_hours = 2
            check_out = '19:30'
        cur.execute('''INSERT INTO attendance 
            (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, late_minutes, early_minutes, overtime_hours, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (emp_no, emp_name, date, check_in, check_out, status, late_minutes, early_minutes, overtime_hours, ''))
        attendance_count += 1
print(f'   已添加 {attendance_count} 条考勤记录')

# ========== 4. 请假管理 ==========
print('\n4. 填充请假数据...')
leave_requests = [
    ('EMP001', '张三', '事假', '2026-06-25', '2026-06-26', 2, '家中有事需要处理', '已批准', '王五', '2026-06-20', '批准'),
    ('EMP003', '王五', '年假', '2026-07-01', '2026-07-05', 5, '年度休假', '待审批', '', '', ''),
    ('EMP005', '孙七', '病假', '2026-06-22', '2026-06-22', 1, '感冒发烧', '已批准', '王五', '2026-06-21', '批准'),
    ('EMP007', '吴九', '事假', '2026-06-28', '2026-06-28', 1, '家庭聚会', '已拒绝', '王五', '2026-06-20', '工作繁忙，暂不批准'),
    ('EMP002', '李四', '调休', '2026-06-24', '2026-06-24', 1, '周末加班调休', '待审批', '', '', ''),
    ('EMP006', '周八', '病假', '2026-06-19', '2026-06-20', 2, '身体不适', '已批准', '王五', '2026-06-18', '批准'),
]
for lr in leave_requests:
    cur.execute('''INSERT INTO leave_requests 
        (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status, approver, approve_date, approve_remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)''', lr)
print(f'   已添加 {len(leave_requests)} 条请假记录')

# ========== 5. 报销管理 ==========
print('\n5. 填充报销数据...')
reimbursements = [
    ('EMP001', '张三', '交通费', 280.00, '2026-06-20', '出差交通费报销', '', '已批准', '李四', '2026-06-21', 280.00, '同意报销'),
    ('EMP004', '赵六', '餐饮费', 156.00, '2026-06-19', '客户招待费用', '', '待审批', '', '', 0, ''),
    ('EMP006', '周八', '办公用品', 320.50, '2026-06-18', '购买办公文具', '', '已批准', '李四', '2026-06-19', 320.50, '同意报销'),
    ('EMP008', '郑十', '通讯费', 100.00, '2026-06-15', '手机话费报销', '', '已拒绝', '李四', '2026-06-16', 0, '超出报销标准'),
    ('EMP002', '李四', '差旅费', 1580.00, '2026-06-10', '外地出差费用', '', '已批准', '王五', '2026-06-12', 1580.00, '同意报销'),
    ('EMP007', '吴九', '办公设备', 850.00, '2026-06-08', '购买检测工具', '', '已批准', '李四', '2026-06-09', 850.00, '同意报销'),
]
for re in reimbursements:
    cur.execute('''INSERT INTO reimbursements 
        (employee_no, employee_name, reimbursement_type, amount, apply_date, description, attachments, status, approver, approve_date, approve_amount, approve_remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', re)
print(f'   已添加 {len(reimbursements)} 条报销记录')

# ========== 6. 设备管理 ==========
print('\n6. 填充设备管理数据...')
device_info = [
    ('DEV001', 'CNC加工中心', '西门子', 'X500', 150000, '德国西门子', '精密零件加工'),
    ('DEV002', '注塑机', '海天', 'ZS-300', 85000, '海天机械', '塑料件注塑'),
    ('DEV003', '激光切割机', '通快', 'LC-6000', 220000, '德国通快', '金属板材切割'),
    ('DEV004', '数控机床', '沈阳机床', 'TK-45', 95000, '沈阳机床厂', '金属零件加工'),
    ('DEV005', '3D打印机', '极光创新', 'FDM-500', 45000, '深圳极光创新', '快速原型制作'),
]
for dev in device_info:
    cur.execute('''INSERT INTO device_info 
        (device_code, device_name, supplier, spec_model, unit_price, manufacturer, remark)
        VALUES (?,?,?,?,?,?,?)''', dev)
print(f'   设备信息: {len(device_info)} 条')

device_stock = [
    ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好'),
    ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好'),
    ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修'),
    ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好'),
    ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好'),
]
for stock in device_stock:
    cur.execute('''INSERT INTO device_stock 
        (device_code, device_name, stock_quantity, device_status, critical_value, storage_location, remark)
        VALUES (?,?,?,?,?,?,?)''', stock)
print(f'   设备库存: {len(device_stock)} 条')

today_date = datetime.date.today()
device_inout = [
    ('DEV001', 'CNC加工中心', '入库', '仓库管理员', 1, '供应商', 'A车间', '张三', (today_date - datetime.timedelta(days=5)).strftime('%Y-%m-%d'), '新设备入库'),
    ('DEV002', '注塑机', '出库', '生产部', 1, '仓库', 'B车间', '李四', (today_date - datetime.timedelta(days=3)).strftime('%Y-%m-%d'), '领用生产'),
    ('DEV003', '激光切割机', '出库', '维修部', 1, 'A车间', '维修车间', '王五', (today_date - datetime.timedelta(days=2)).strftime('%Y-%m-%d'), '送修'),
    ('DEV004', '数控机床', '入库', '仓库管理员', 2, '供应商', '仓库', '赵六', (today_date - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), '新设备入库'),
    ('DEV005', '3D打印机', '出库', '研发部', 1, '仓库', '研发部', '孙七', today_date.strftime('%Y-%m-%d'), '研发领用'),
]
for io in device_inout:
    cur.execute('''INSERT INTO device_inout 
        (device_code, device_name, operation_type, recipient, quantity, source, destination, handler, operation_date, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?)''', io)
print(f'   出入库记录: {len(device_inout)} 条')

device_purchase = [
    ('DEV006', '焊接机器人', 2, '2026-07-01', '自动化生产线'),
    ('DEV007', '检测设备', 1, '2026-07-15', '质量检测'),
    ('DEV008', '空压机', 3, '2026-08-01', '车间供气'),
    ('DEV009', '冷却系统', 1, '2026-06-20', '设备冷却'),
]
for pck in device_purchase:
    cur.execute('''INSERT INTO device_purchase 
        (device_code, device_name, purchase_quantity, purchase_date, remark)
        VALUES (?,?,?,?,?)''', pck)
print(f'   设备采购计划: {len(device_purchase)} 条')

# ========== 7. 供应商和产品 ==========
print('\n7. 填充供应商和产品数据...')
suppliers = [
    ('西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
    ('宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
    ('沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
    ('深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
    ('上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
]
for sup in suppliers:
    cur.execute('''INSERT INTO suppliers 
        (supplier_name, contact_person, person_in_charge, phone, zip_code, fax, address, supplier_type, quality_system)
        VALUES (?,?,?,?,?,?,?,?,?)''', sup)
print(f'   供应商: {len(suppliers)} 家')

supplier_products = [
    (1, 'DWG001', 'X500', 'CNC加工中心', 150000, 0.25),
    (1, 'DWG003', 'LC-6000', '激光切割机', 220000, 0.15),
    (2, 'DWG002', 'ZS-300', '注塑机', 85000, 0.30),
    (3, 'DWG004', 'TK-45', '数控机床', 95000, 0.20),
    (4, 'DWG005', 'FDM-500', '3D打印机', 45000, 0.10),
]
for sp in supplier_products:
    cur.execute('''INSERT INTO supplier_products 
        (supplier_id, drawing_no, model, spec, unit_price, proportion)
        VALUES (?,?,?,?,?,?)''', sp)
print(f'   供应商产品: {len(supplier_products)} 种')

conn.commit()
conn.close()
print('\n✅ 所有旧模块数据恢复完成！')
