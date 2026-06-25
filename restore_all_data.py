import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()
today = datetime.date.today().strftime('%Y-%m-%d')

print('正在恢复所有模块数据...')

# ========== 人力资源管理 ==========
print('\n1. 填充员工档案数据...')
employees = [
    ('EMP001', '张三', '男', '1990-01-15', '13800138001', 'zhangsan@company.com', '110101199001150001', '技术部', '高级工程师', '2015-06-01', '在职', '本科', '北京市朝阳区', '李四', '13900139002', '核心技术骨干'),
    ('EMP002', '李四', '女', '1992-03-20', '13800138002', 'lisi@company.com', '110101199203200002', '财务部', '财务主管', '2016-03-15', '在职', '本科', '北京市海淀区', '王五', '13900139003', '负责公司财务管理'),
    ('EMP003', '王五', '男', '1988-07-10', '13800138003', 'wangwu@company.com', '110101198807100003', '人事部', '人事经理', '2014-09-01', '在职', '硕士', '北京市西城区', '赵六', '13900139004', '负责人力资源管理'),
    ('EMP004', '赵六', '女', '1993-11-25', '13800138004', 'zhaoliu@company.com', '110101199311250004', '采购部', '采购员', '2017-08-20', '在职', '大专', '北京市东城区', '孙七', '13900139005', '负责设备采购'),
    ('EMP005', '孙七', '男', '1991-05-08', '13800138005', 'sunqi@company.com', '110101199105080005', '生产部', '车间主任', '2015-12-01', '在职', '大专', '北京市丰台区', '周八', '13900139006', '负责车间生产管理'),
    ('EMP006', '周八', '女', '1994-09-18', '13800138006', 'zhouba@company.com', '110101199409180006', '技术部', '工程师', '2018-04-10', '在职', '本科', '北京市石景山区', '吴九', '13900139007', '技术研发'),
    ('EMP007', '吴九', '男', '1989-02-14', '13800138007', 'wujiu@company.com', '110101198902140007', '质量部', '质量主管', '2013-07-01', '在职', '本科', '北京市通州区', '郑十', '13900139008', '负责质量检测'),
    ('EMP008', '郑十', '女', '1995-06-30', '13800138008', 'zhengshi@company.com', '110101199506300008', '市场部', '市场专员', '2019-01-15', '在职', '本科', '北京市顺义区', '张三', '13900139001', '市场推广'),
]
for emp in employees:
    cur.execute('''INSERT OR REPLACE INTO employees 
        (employee_no, employee_name, gender, birth_date, phone, email, id_card, department, position, hire_date, status, education, address, emergency_contact, emergency_phone, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', emp)

print(f'   已添加 {len(employees)} 名员工')

# ========== 工资管理 ==========
print('\n2. 填充工资数据...')
salary_data = [
    ('EMP001', 'D001', '技术部', '张三', '2026', '06', 15000, 2000, 17000, 3000, 500, 0, 50, 800, 2000, 1200, 300, 450, 150, 20500, 16000),
    ('EMP002', 'D002', '财务部', '李四', '2026', '06', 12000, 1800, 13800, 2500, 300, 0, 50, 600, 1500, 960, 240, 360, 120, 16600, 13420),
    ('EMP003', 'D003', '人事部', '王五', '2026', '06', 13000, 2200, 15200, 2800, 400, 0, 50, 700, 1600, 1040, 260, 390, 130, 18450, 14930),
    ('EMP004', 'D004', '采购部', '赵六', '2026', '06', 8000, 1000, 9000, 1500, 200, 0, 50, 400, 800, 640, 160, 240, 80, 10950, 9030),
    ('EMP005', 'D005', '生产部', '孙七', '2026', '06', 9000, 1500, 10500, 1800, 250, 0, 50, 500, 900, 720, 180, 270, 90, 12650, 10590),
    ('EMP006', 'D001', '技术部', '周八', '2026', '06', 11000, 1500, 12500, 2200, 350, 0, 50, 650, 1300, 880, 220, 330, 110, 15350, 12810),
    ('EMP007', 'D007', '质量部', '吴九', '2026', '06', 10000, 1600, 11600, 2000, 300, 0, 50, 600, 1200, 800, 200, 300, 100, 14050, 11650),
    ('EMP008', 'D008', '市场部', '郑十', '2026', '06', 8500, 1200, 9700, 1600, 250, 0, 50, 450, 950, 680, 170, 255, 85, 11650, 9490),
]
for sal in salary_data:
    cur.execute('''INSERT INTO salary_info 
        (personal_salary_no, department_no, department_name, employee_name, salary_year, salary_month,
         position_salary, seniority_salary, fixed_total, performance_salary, overtime_salary,
         supplement_deduct, one_child_subsidy, housing_subsidy, housing_fund, endowment_insurance,
         unemployment_insurance, medical_insurance, income_tax, total_salary, net_salary)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', sal)

print(f'   已添加 {len(salary_data)} 条工资记录')

# ========== 考勤管理 ==========
print('\n3. 填充考勤数据...')
employee_names = ['张三', '李四', '王五', '赵六', '孙七', '周八', '吴九', '郑十']
attendance_count = 0
for i in range(8):
    for day_offset in range(10):
        date = (datetime.date.today() - datetime.timedelta(days=day_offset)).strftime('%Y-%m-%d')
        if day_offset % 7 == 6 or day_offset % 7 == 5:
            continue
        status = '正常'
        late_minutes = 0
        overtime_hours = 0
        if day_offset % 5 == 0:
            status = '迟到'
            late_minutes = 30
        elif day_offset % 4 == 0:
            status = '正常'
            overtime_hours = 2
        cur.execute('''INSERT INTO attendance 
            (employee_no, employee_name, attendance_date, check_in, check_out, status, late_minutes, early_leave_minutes, overtime_hours, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (f'EMP00{i+1}', employee_names[i], date, 
             '08:30' if status == '正常' else '09:00', 
             '17:30' if overtime_hours == 0 else '19:30', 
             status, late_minutes, 0, overtime_hours, ''))
        attendance_count += 1

print(f'   已添加 {attendance_count} 条考勤记录')

# ========== 请假管理 ==========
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

# ========== 报销管理 ==========
print('\n5. 填充报销数据...')
reimbursements = [
    ('EMP001', '张三', '交通费', 280.00, '2026-06-20', '出差交通费报销', '已批准', '李四', '2026-06-21', 280.00, '同意报销'),
    ('EMP004', '赵六', '餐饮费', 156.00, '2026-06-19', '客户招待费用', '待审批', '', '', 0, ''),
    ('EMP006', '周八', '办公用品', 320.50, '2026-06-18', '购买办公文具', '已批准', '李四', '2026-06-19', 320.50, '同意报销'),
    ('EMP008', '郑十', '通讯费', 100.00, '2026-06-15', '手机话费报销', '已拒绝', '李四', '2026-06-16', 0, '超出报销标准'),
    ('EMP002', '李四', '差旅费', 1580.00, '2026-06-10', '外地出差费用', '已批准', '王五', '2026-06-12', 1580.00, '同意报销'),
    ('EMP007', '吴九', '办公设备', 850.00, '2026-06-08', '购买检测工具', '已批准', '李四', '2026-06-09', 850.00, '同意报销'),
]
for re in reimbursements:
    cur.execute('''INSERT INTO reimbursements 
        (employee_no, employee_name, expense_type, amount, expense_date, description, status, approver, approve_date, approve_amount, approve_remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)''', re)

print(f'   已添加 {len(reimbursements)} 条报销记录')

# ========== 设备管理 ==========
print('\n6. 填充设备管理数据...')
device_info = [
    ('DEV001', 'CNC加工中心', 'SUP001', '型号X500', 150000, '德国西门子', '2024-01-15', '正常', '精密零件加工'),
    ('DEV002', '注塑机', 'SUP002', '型号ZS-300', 85000, '海天机械', '2023-06-20', '正常', '塑料件注塑'),
    ('DEV003', '激光切割机', 'SUP001', '型号LC-6000', 220000, '德国通快', '2024-03-10', '维修中', '金属板材切割'),
    ('DEV004', '数控机床', 'SUP003', '型号TK-45', 95000, '沈阳机床', '2022-11-05', '正常', '金属零件加工'),
    ('DEV005', '3D打印机', 'SUP004', '型号FDM-500', 45000, '极光创新', '2024-05-20', '正常', '快速原型制作'),
]
for dev in device_info:
    cur.execute('''INSERT OR REPLACE INTO device_info 
        (device_code, device_name, supplier_code, spec_model, price, brand, purchase_date, status, remark)
        VALUES (?,?,?,?,?,?,?,?,?)''', dev)

device_stock = [
    ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好'),
    ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好'),
    ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修'),
    ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好'),
    ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好'),
]
for stock in device_stock:
    cur.execute('''INSERT OR REPLACE INTO device_stock 
        (device_code, device_name, stock_quantity, device_status, critical_value, storage_location, remark)
        VALUES (?,?,?,?,?,?,?)''', stock)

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
        (device_code, device_name, inout_type, operator, quantity, from_location, to_location, responsible_person, inout_date, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?)''', io)

device_purchase = [
    ('PCK001', 'DEV006', '焊接机器人', 'ABB', 2, 180000, '2026-07-01', '待采购', '自动化生产线'),
    ('PCK002', 'DEV007', '检测设备', '三丰', 1, 120000, '2026-07-15', '已下单', '质量检测'),
    ('PCK003', 'DEV008', '空压机', '阿特拉斯', 3, 45000, '2026-08-01', '待采购', '车间供气'),
    ('PCK004', 'DEV009', '冷却系统', '约克', 1, 80000, '2026-06-20', '已到货', '设备冷却'),
]
for pck in device_purchase:
    cur.execute('''INSERT INTO device_purchase 
        (purchase_no, device_code, device_name, brand, quantity, unit_price, expect_date, status, remark)
        VALUES (?,?,?,?,?,?,?,?,?)''', pck)

print(f'   已添加设备数据')

# ========== 采购供应管理 ==========
print('\n7. 填充采购供应管理数据...')
suppliers = [
    ('SUP001', '西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
    ('SUP002', '宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
    ('SUP003', '沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
    ('SUP004', '深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
    ('SUP005', '上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
]
for sup in suppliers:
    cur.execute('''INSERT OR REPLACE INTO suppliers 
        (supplier_code, supplier_name, contact_person, person_in_charge, phone, zip_code, fax, address, supplier_type, quality_system)
        VALUES (?,?,?,?,?,?,?,?,?,?)''', sup)

supplier_products = [
    (1, 'DEV001', 'CNC加工中心', '型号X500', 150000, '现货', '2026-12-31'),
    (1, 'DEV003', '激光切割机', '型号LC-6000', 220000, '现货', '2026-12-31'),
    (2, 'DEV002', '注塑机', '型号ZS-300', 85000, '现货', '2026-12-31'),
    (3, 'DEV004', '数控机床', '型号TK-45', 95000, '现货', '2026-12-31'),
    (4, 'DEV005', '3D打印机', '型号FDM-500', 45000, '现货', '2026-12-31'),
]
for sp in supplier_products:
    cur.execute('''INSERT INTO supplier_products 
        (supplier_id, product_code, product_name, spec_model, unit_price, stock_status, valid_until)
        VALUES (?,?,?,?,?,?,?)''', sp)

buyer_evaluations = [
    ('BUY001', '赵六', '2026-06', 95, '采购及时，成本控制良好', '王五'),
    ('BUY002', '郑十', '2026-06', 88, '工作认真，有待提升', '王五'),
    ('BUY003', '周八', '2026-06', 98, '优秀采购经理', '王五'),
]
for be in buyer_evaluations:
    cur.execute('''INSERT INTO buyer_evaluations 
        (buyer_no, buyer_name, evaluation_period, score, evaluation, evaluator)
        VALUES (?,?,?,?,?,?)''', be)

reserve_quota = [
    ('DEV001', 'CNC加工中心', 3, 1, 5, 'A类'),
    ('DEV002', '注塑机', 5, 2, 8, 'A类'),
    ('DEV003', '激光切割机', 1, 1, 2, 'B类'),
    ('DEV004', '数控机床', 4, 1, 6, 'A类'),
    ('DEV005', '3D打印机', 2, 1, 3, 'C类'),
]
for rq in reserve_quota:
    cur.execute('''INSERT INTO reserve_quota 
        (material_code, material_name, stock_quantity, safety_stock, max_stock, abc_category)
        VALUES (?,?,?,?,?,?)''', rq)

eval_params = [
    ('P001', '产品质量', 30, '产品合格率'),
    ('P002', '交货准时', 25, '按时交货率'),
    ('P003', '服务态度', 20, '售后服务质量'),
    ('P004', '价格竞争力', 15, '价格合理性'),
    ('P005', '技术支持', 10, '技术支持能力'),
]
for ep in eval_params:
    cur.execute('''INSERT INTO quality_eval_params 
        (param_code, param_name, weight, description)
        VALUES (?,?,?,?)''', ep)

purchase_plans = [
    ('PP001', '2026-Q3', '设备采购', 500000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP002', '2026-Q3', '原材料采购', 300000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP003', '2026-Q4', '设备采购', 600000, '2026-10-01', '2026-12-31', '待审批'),
]
for pp in purchase_plans:
    cur.execute('''INSERT INTO purchase_plans 
        (plan_no, plan_period, plan_type, total_amount, start_date, end_date, status)
        VALUES (?,?,?,?,?,?,?)''', pp)

product_contracts = [
    ('CT001', 'SUP001', '西门子中国', '2026-06-01', 300000, 'CNC加工中心x2', '已生效', '2026-07-31', '张三'),
    ('CT002', 'SUP002', '宁波海天', '2026-05-15', 170000, '注塑机x2', '已生效', '2026-06-30', '赵六'),
    ('CT003', 'SUP005', '上海ABB', '2026-06-20', 180000, '焊接机器人x1', '待签署', '2026-08-31', '周八'),
]
for pc in product_contracts:
    cur.execute('''INSERT INTO product_contracts 
        (contract_no, supplier_code, supplier_name, sign_date, total_amount, contract_terms, status, delivery_date, responsible_person)
        VALUES (?,?,?,?,?,?,?,?,?)''', pc)

supply_plan_notices = [
    ('DN001', 'CT001', 'SUP001', '西门子中国', 'CNC加工中心x2', '2026-07-15', '待确认', '张三'),
    ('DN002', 'CT002', 'SUP002', '宁波海天', '注塑机x2', '2026-06-25', '已确认', '赵六'),
]
for dn in supply_plan_notices:
    cur.execute('''INSERT INTO supply_plan_notices 
        (notice_no, contract_no, supplier_code, supplier_name, material_name, arrival_date, status, creator)
        VALUES (?,?,?,?,?,?,?,?)''', dn)

plan_tracking = [
    ('PP001', '设备采购', '2026-Q3', 500000, 300000, 60, '执行顺利'),
    ('PP002', '原材料采购', '2026-Q3', 300000, 250000, 83, '执行顺利'),
    ('PP003', '设备采购', '2026-Q4', 600000, 0, 0, '未开始'),
]
for pt in plan_tracking:
    cur.execute('''INSERT INTO plan_tracking 
        (plan_no, plan_name, plan_period, total_amount, completed_amount, completion_rate, remark)
        VALUES (?,?,?,?,?,?,?)''', pt)

inspection_requests = [
    ('IO001', 'DEV001', 'CNC加工中心', '2026-06-15', '新设备到货检验', '合格', '王五'),
    ('IO002', 'DEV004', '数控机床', '2026-06-10', '新设备到货检验', '合格', '王五'),
    ('IO003', 'DEV003', '激光切割机', '2026-06-05', '维修后检验', '待检', '吴九'),
]
for io in inspection_requests:
    cur.execute('''INSERT INTO inspection_requests 
        (inspection_no, material_code, material_name, inspection_date, inspection_reason, result, inspector)
        VALUES (?,?,?,?,?,?,?)''', io)

department_expenses = [
    ('2026-06', '技术部', '设备维护', 5000, 'CNC加工中心保养'),
    ('2026-06', '财务部', '办公费用', 2000, '办公用品采购'),
    ('2026-06', '采购部', '差旅费用', 3500, '供应商考察'),
    ('2026-06', '生产部', '原材料', 25000, '本月原材料采购'),
]
for ed in department_expenses:
    cur.execute('''INSERT INTO department_expenses 
        (period, department, expense_type, amount, remark)
        VALUES (?,?,?,?,?)''', ed)

quality_rectification = [
    ('QC001', 'SUP002', '宁波海天', '产品表面瑕疵', '2026-06-10', '已整改', '吴九', '已完成整改'),
    ('QC002', 'SUP004', '极光创新', '交货延迟', '2026-06-05', '已整改', '吴九', '已完成整改'),
]
for qc in quality_rectification:
    cur.execute('''INSERT INTO quality_rectification 
        (rectification_no, supplier_code, supplier_name, problem_description, issue_date, status, handler, remark)
        VALUES (?,?,?,?,?,?,?,?)''', qc)

unqualified_notices = [
    ('NCI001', 'DEV002', '注塑机零件', '尺寸偏差', '2026-06-12', '退货', '赵六', '已退回供应商'),
    ('NCI002', '原材料', '铝合金板材', '厚度不符', '2026-06-08', '让步接收', '周八', '经检验可使用'),
]
for nci in unqualified_notices:
    cur.execute('''INSERT INTO unqualified_notices 
        (notice_no, material_code, material_name, unqualified_reason, issue_date, handling_method, handler, remark)
        VALUES (?,?,?,?,?,?,?,?)''', nci)

cost_analyses = [
    ('2026-06', '设备采购', 350000, 330000, 20000, '成本节约'),
    ('2026-06', '原材料采购', 250000, 260000, -10000, '价格上涨'),
    ('2026-05', '设备采购', 280000, 275000, 5000, '成本节约'),
]
for ca in cost_analyses:
    cur.execute('''INSERT INTO cost_analyses 
        (period, category, budget_amount, actual_amount, variance, remark)
        VALUES (?,?,?,?,?,?)''', ca)

quality_performances = [
    ('2026-06', 'SUP001', '西门子', 98, 'A', '优秀'),
    ('2026-06', 'SUP002', '海天', 92, 'B', '良好'),
    ('2026-06', 'SUP003', '沈阳机床', 95, 'A', '优秀'),
    ('2026-06', 'SUP004', '极光创新', 88, 'B', '良好'),
    ('2026-06', 'SUP005', 'ABB', 99, 'A', '优秀'),
]
for qa in quality_performances:
    cur.execute('''INSERT INTO quality_performances 
        (period, supplier_code, supplier_name, score, grade, remark)
        VALUES (?,?,?,?,?,?)''', qa)

workshop_plans = [
    ('WP001', 'A车间', '精密零件加工', '2026-06-20', '2026-06-25', 500, 420, 84),
    ('WP002', 'B车间', '塑料件注塑', '2026-06-18', '2026-06-24', 800, 750, 94),
    ('WP003', 'A车间', '金属件加工', '2026-06-22', '2026-06-28', 300, 0, 0),
]
for wp in workshop_plans:
    cur.execute('''INSERT INTO workshop_plans 
        (plan_no, workshop, product_name, start_date, end_date, planned_quantity, actual_quantity, completion_rate)
        VALUES (?,?,?,?,?,?,?,?)''', wp)

print(f'   已添加采购供应数据')

conn.commit()
conn.close()
print('\n✅ 所有模块数据恢复完成！')
