import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()
today = datetime.date.today().strftime('%Y-%m-%d')

print('正在恢复所有模块数据...')

# ========== 考勤管理 ==========
print('\n1. 填充考勤数据...')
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
            (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, late_minutes, early_minutes, overtime_hours, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (f'EMP00{i+1}', employee_names[i], date, 
             '08:30' if status == '正常' else '09:00', 
             '17:30' if overtime_hours == 0 else '19:30', 
             status, late_minutes, 0, overtime_hours, ''))
        attendance_count += 1

print(f'   已添加 {attendance_count} 条考勤记录')

# ========== 请假管理 ==========
print('\n2. 填充请假数据...')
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
print('\n3. 填充报销数据...')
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

# ========== 设备管理 ==========
print('\n4. 填充设备管理数据...')
device_info = [
    ('DEV001', 'CNC加工中心', '西门子', '型号X500', 150000, '德国西门子', '精密零件加工'),
    ('DEV002', '注塑机', '海天', '型号ZS-300', 85000, '海天机械', '塑料件注塑'),
    ('DEV003', '激光切割机', '通快', '型号LC-6000', 220000, '德国通快', '金属板材切割'),
    ('DEV004', '数控机床', '沈阳机床', '型号TK-45', 95000, '沈阳机床厂', '金属零件加工'),
    ('DEV005', '3D打印机', '极光创新', '型号FDM-500', 45000, '深圳极光创新', '快速原型制作'),
]
for dev in device_info:
    cur.execute('''INSERT OR REPLACE INTO device_info 
        (device_code, device_name, supplier, spec_model, unit_price, manufacturer, remark)
        VALUES (?,?,?,?,?,?,?)''', dev)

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
        (device_code, device_name, operation_type, recipient, quantity, source, destination, handler, operation_date, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?)''', io)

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

print(f'   已添加设备数据')

# ========== 采购供应管理 ==========
print('\n5. 填充采购供应管理数据...')
suppliers = [
    ('西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
    ('宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
    ('沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
    ('深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
    ('上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
]
for sup in suppliers:
    cur.execute('''INSERT OR REPLACE INTO suppliers 
        (supplier_name, contact_person, person_in_charge, phone, zip_code, fax, address, supplier_type, quality_system)
        VALUES (?,?,?,?,?,?,?,?,?)''', sup)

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

quality_eval_params = [
    ('P001', '产品质量', 30, '产品合格率'),
    ('P002', '交货准时', 25, '按时交货率'),
    ('P003', '服务态度', 20, '售后服务质量'),
    ('P004', '价格竞争力', 15, '价格合理性'),
    ('P005', '技术支持', 10, '技术支持能力'),
]
for ep in quality_eval_params:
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
    ('CT001', '西门子中国', '2026-06-01', 300000, 'CNC加工中心x2', '已生效', '2026-07-31', '张三'),
    ('CT002', '宁波海天', '2026-05-15', 170000, '注塑机x2', '已生效', '2026-06-30', '赵六'),
    ('CT003', '上海ABB', '2026-06-20', 180000, '焊接机器人x1', '待签署', '2026-08-31', '周八'),
]
for pc in product_contracts:
    cur.execute('''INSERT INTO product_contracts 
        (contract_no, supplier, sign_date, total_amount, contract_terms, remark, delivery_date, responsible_person)
        VALUES (?,?,?,?,?,?,?,?)''', pc)

supply_plan_notices = [
    ('西门子中国', 'CNC加工中心', 'X500', '台', 2, '2026-07-15', 150000, '待确认'),
    ('宁波海天', '注塑机', 'ZS-300', '台', 2, '2026-06-25', 85000, '已确认'),
]
for dn in supply_plan_notices:
    cur.execute('''INSERT INTO supply_plan_notices 
        (supplier_name, material_name, spec_model, unit, supply_quantity, arrival_date, unit_price, remark)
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
    ('QC001', '宁波海天', '产品表面瑕疵', '2026-06-10', '已整改', '吴九', '已完成整改'),
    ('QC002', '极光创新', '交货延迟', '2026-06-05', '已整改', '吴九', '已完成整改'),
]
for qc in quality_rectification:
    cur.execute('''INSERT INTO quality_rectification 
        (rectification_no, supplier, problem_description, issue_date, status, handler, remark)
        VALUES (?,?,?,?,?,?,?)''', qc)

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
    ('2026-06', '西门子', 98, 'A', '优秀'),
    ('2026-06', '海天', 92, 'B', '良好'),
    ('2026-06', '沈阳机床', 95, 'A', '优秀'),
    ('2026-06', '极光创新', 88, 'B', '良好'),
    ('2026-06', 'ABB', 99, 'A', '优秀'),
]
for qa in quality_performances:
    cur.execute('''INSERT INTO quality_performances 
        (period, supplier, score, grade, remark)
        VALUES (?,?,?,?,?)''', qa)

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
