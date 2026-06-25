import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print('正在填充采购供应管理数据...')

# 采购员
buyers = [
    ('赵六', '13800138004', '北京市东城区'),
    ('周八', '13800138006', '北京市石景山区'),
    ('郑十', '13800138008', '北京市顺义区'),
]
for b in buyers:
    cur.execute('''INSERT INTO buyers 
        (buyer_name, phone, home_address)
        VALUES (?,?,?)''', b)
print(f'  采购员: {len(buyers)} 条')

# 采购员评价
buyer_evaluations = [
    ('采购及时', 95.0, 1),
    ('成本控制', 92.0, 1),
    ('工作认真', 88.0, 2),
    ('优秀采购', 98.0, 3),
]
for be in buyer_evaluations:
    cur.execute('''INSERT INTO buyer_evaluations 
        (evaluation_param, evaluation_value, buyer_id)
        VALUES (?,?,?)''', be)
print(f'  采购员评价: {len(buyer_evaluations)} 条')

# 储备定额
reserve_quota = [
    ('CNC加工中心', 3, 5, 1),
    ('注塑机', 5, 8, 2),
    ('激光切割机', 1, 2, 1),
    ('数控机床', 4, 6, 1),
    ('3D打印机', 2, 3, 1),
]
for rq in reserve_quota:
    cur.execute('''INSERT INTO reserve_quota 
        (material_name, standard_quota, high_quota, low_quota)
        VALUES (?,?,?,?)''', rq)
print(f'  储备定额: {len(reserve_quota)} 条')

# 质量评定参数
quality_eval_params = [
    ('90-100', 'A'),
    ('80-89', 'B'),
    ('70-79', 'C'),
    ('60-69', 'D'),
    ('<60', 'E'),
]
for qp in quality_eval_params:
    cur.execute('''INSERT INTO quality_eval_params 
        (param_range, result_level)
        VALUES (?,?)''', qp)
print(f'  质量评定参数: {len(quality_eval_params)} 条')

# 采购计划
purchase_plans = [
    ('DWG006', '焊接机器人', '台', 2.0, 'ABB', '2026-07-01', '自动化生产线'),
    ('DWG007', '检测设备', '台', 1.0, '三丰', '2026-07-15', '质量检测'),
    ('DWG008', '空压机', '台', 3.0, '阿特拉斯', '2026-08-01', '车间供气'),
    ('DWG009', '冷却系统', '套', 1.0, '约克', '2026-06-20', '设备冷却'),
]
for pp in purchase_plans:
    cur.execute('''INSERT INTO purchase_plans 
        (drawing_no, material_name, unit, quantity, supplier, plan_date, remark)
        VALUES (?,?,?,?,?,?,?)''', pp)
print(f'  采购计划: {len(purchase_plans)} 条')

# 订货合同
product_contracts = [
    ('CT202606001', 'CNC加工中心x2', '西门子中国', 300000.0, '2026-06-01', '已生效'),
    ('CT202605002', '注塑机x2', '宁波海天', 170000.0, '2026-05-15', '已生效'),
    ('CT202606003', '焊接机器人x1', '上海ABB', 180000.0, '2026-06-20', '待签署'),
]
for pc in product_contracts:
    cur.execute('''INSERT INTO product_contracts 
        (contract_no, contract_terms, supplier, total_amount, sign_date, remark)
        VALUES (?,?,?,?,?,?)''', pc)
print(f'  订货合同: {len(product_contracts)} 条')

# 供货计划通知
supply_plan_notices = [
    ('西门子中国', 'CNC加工中心', 'X500', '台', 2.0, '2026-07-15', 150000.0, '待确认'),
    ('宁波海天', '注塑机', 'ZS-300', '台', 2.0, '2026-06-25', 85000.0, '已确认'),
]
for sn in supply_plan_notices:
    cur.execute('''INSERT INTO supply_plan_notices 
        (supplier_name, material_name, spec_model, unit, supply_quantity, arrival_date, unit_price, remark)
        VALUES (?,?,?,?,?,?,?,?)''', sn)
print(f'  供货计划通知: {len(supply_plan_notices)} 条')

# 计划跟踪
plan_tracking = [
    ('DWG001', 'CNC加工中心', '台', '西门子', 3.0, 2.0, 2.0, '已到货', '合格', '已开票', '执行顺利'),
    ('DWG002', '注塑机', '台', '海天', 5.0, 2.0, 2.0, '已到货', '合格', '已开票', '执行顺利'),
    ('DWG006', '焊接机器人', '台', 'ABB', 2.0, 0.0, 0.0, '未到货', '', '', '待发货'),
]
for pt in plan_tracking:
    cur.execute('''INSERT INTO plan_tracking 
        (drawing_no, material_name, unit, supplier_name, current_stock, supply_quantity, arrived_quantity, purchase_status, quality_status, invoice_status, remark)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)''', pt)
print(f'  计划跟踪: {len(plan_tracking)} 条')

# 报检申请
inspection_requests = [
    ('2026-06-15', 'CNC加工中心', 'DWG001', 1.0, 2.0, '合格', '新设备到货检验'),
    ('2026-06-10', '数控机床', 'DWG004', 1.0, 4.0, '合格', '新设备到货检验'),
    ('2026-06-05', '激光切割机', 'DWG003', 1.0, 1.0, '待检', '维修后检验'),
]
for ir in inspection_requests:
    cur.execute('''INSERT INTO inspection_requests 
        (arrival_date, component_name, drawing_no, per_unit_quantity, quantity, inspection_result, remark)
        VALUES (?,?,?,?,?,?,?)''', ir)
print(f'  报检申请: {len(inspection_requests)} 条')

# 科室费用
department_expenses = [
    ('设备维护费', 5000.0, '2026-06-10', '张三', '2026-06-10'),
    ('办公费用', 2000.0, '2026-06-15', '李四', '2026-06-15'),
    ('差旅费用', 3500.0, '2026-06-20', '赵六', '2026-06-20'),
    ('原材料费用', 25000.0, '2026-06-25', '孙七', '2026-06-25'),
]
for de in department_expenses:
    cur.execute('''INSERT INTO department_expenses 
        (expense_name, expense_amount, occur_date, recorder, record_date)
        VALUES (?,?,?,?,?)''', de)
print(f'  科室费用: {len(department_expenses)} 条')

# 质量整改
quality_rectification = [
    ('QZ001', '产品表面瑕疵', '调整工艺参数', '2026-06-12', '2026-06-08', '2026-06-10', '已收到，同意整改', '王经理'),
    ('QZ002', '交货延迟', '更换物流公司', '2026-06-08', '2026-06-03', '2026-06-05', '已收到，正在处理', '李经理'),
]
for qr in quality_rectification:
    cur.execute('''INSERT INTO quality_rectification 
        (quality_no, reason_analysis, measures, execute_date, send_date, receive_date, receive_feedback, supplier_signature)
        VALUES (?,?,?,?,?,?,?,?)''', qr)
print(f'  质量整改: {len(quality_rectification)} 条')

# 不合格品通知单
unqualified_notices = [
    ('宁波海天', 'QZ001', '退货处理', '2026-06-12', '2026-06-14', '张经理'),
    ('极光创新', 'QZ002', '让步接收', '2026-06-05', '2026-06-07', '李经理'),
]
for un in unqualified_notices:
    cur.execute('''INSERT INTO unqualified_notices 
        (supplier_name, quality_no, department_opinion, return_date, handle_date, manager_signature)
        VALUES (?,?,?,?,?,?)''', un)
print(f'  不合格品通知: {len(unqualified_notices)} 条')

# 成本分析
cost_analyses = [
    ('西门子中国', 'CNC加工中心', 300000.0, 2.0, 150000.0, '2026-06-15'),
    ('宁波海天', '注塑机', 170000.0, 2.0, 85000.0, '2026-06-10'),
    ('上海ABB', '焊接机器人', 180000.0, 1.0, 180000.0, '2026-06-20'),
]
for ca in cost_analyses:
    cur.execute('''INSERT INTO cost_analyses 
        (supplier, product_name, total_amount, quantity, unit_price, analysis_date)
        VALUES (?,?,?,?,?,?)''', ca)
print(f'  成本分析: {len(cost_analyses)} 条')

# 质量业绩
quality_performances = [
    ('西门子中国', '赵六', 'CNC加工中心', 10.0, 10.0, 0.0, 100.0, 100.0, 98.0, 'A', '2026-06-15'),
    ('宁波海天', '周八', '注塑机', 20.0, 20.0, 1.0, 95.0, 95.0, 92.0, 'B', '2026-06-10'),
    ('沈阳机床', '赵六', '数控机床', 15.0, 15.0, 0.0, 100.0, 100.0, 95.0, 'A', '2026-06-12'),
    ('深圳极光', '郑十', '3D打印机', 8.0, 8.0, 0.0, 100.0, 100.0, 88.0, 'B', '2026-06-08'),
    ('上海ABB', '周八', '焊接机器人', 5.0, 5.0, 0.0, 100.0, 100.0, 99.0, 'A', '2026-06-20'),
]
for qp in quality_performances:
    cur.execute('''INSERT INTO quality_performances 
        (supplier, buyer, product_name, order_quantity, arrival_quantity, unqualified_quantity, compliance_rate, qualified_rate, score, level, analysis_date)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)''', qp)
print(f'  质量业绩: {len(quality_performances)} 条')

# 车间计划
workshop_plans = [
    ('DWG010', 'X500', '精密零件', 500.0, '件', 'A车间', '2026-06-20'),
    ('DWG011', 'ZS-300', '塑料件', 800.0, '件', 'B车间', '2026-06-18'),
    ('DWG012', 'TK-45', '金属件', 300.0, '件', 'A车间', '2026-06-22'),
]
for wp in workshop_plans:
    cur.execute('''INSERT INTO workshop_plans 
        (drawing_no, model, product_name, quantity, unit, workshop_name, plan_date)
        VALUES (?,?,?,?,?,?,?)''', wp)
print(f'  车间计划: {len(workshop_plans)} 条')

conn.commit()
conn.close()
print('\n✅ 采购供应管理数据填充完成！')
