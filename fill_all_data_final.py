import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()
today = datetime.date.today().strftime('%Y-%m-%d')

print('正在填充所有模块数据...')

# 1. 设备库存
cur.execute('DELETE FROM device_stock')
device_stock = [
    ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好', today),
    ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好', today),
    ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修', today),
    ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好', today),
    ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好', today),
]
for stock in device_stock:
    cur.execute('INSERT INTO device_stock (device_code, device_name, stock_quantity, device_status, critical_value, storage_location, remark, updated_at) VALUES (?,?,?,?,?,?,?,?)', stock)

# 2. 供应商档案
cur.execute('DELETE FROM suppliers')
suppliers = [
    ('西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001', today),
    ('宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001', today),
    ('沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001', today),
    ('深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001', today),
    ('上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001', today),
]
for sup in suppliers:
    cur.execute('INSERT INTO suppliers (supplier_name, contact_person, person_in_charge, phone, zip_code, fax, address, supplier_type, quality_system, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)', sup)

# 3. 供应商产品
cur.execute('DELETE FROM supplier_products')
supplier_products = [
    (1, 'DWG001', 'X500', 'CNC加工中心', 150000, 0.25, today),
    (1, 'DWG003', 'LC-6000', '激光切割机', 220000, 0.15, today),
    (2, 'DWG002', 'ZS-300', '注塑机', 85000, 0.30, today),
    (3, 'DWG004', 'TK-45', '数控机床', 95000, 0.20, today),
    (4, 'DWG005', 'FDM-500', '3D打印机', 45000, 0.10, today),
]
for sp in supplier_products:
    cur.execute('INSERT INTO supplier_products (supplier_id, drawing_no, model, spec, unit_price, proportion, created_at) VALUES (?,?,?,?,?,?,?)', sp)

# 4. 采购计划
cur.execute('DELETE FROM purchase_plans')
purchase_plans = [
    ('DWG006', '焊接机器人', '台', 2, 'ABB', '2026-07-01', '自动化生产线'),
    ('DWG007', '检测设备', '台', 1, '三丰', '2026-07-15', '质量检测'),
    ('DWG008', '空压机', '台', 3, '阿特拉斯', '2026-08-01', '车间供气'),
    ('DWG009', '冷却系统', '套', 1, '约克', '2026-06-20', '设备冷却'),
]
for pp in purchase_plans:
    cur.execute('INSERT INTO purchase_plans (drawing_no, material_name, unit, quantity, supplier, plan_date, remark) VALUES (?,?,?,?,?,?,?)', pp)

# 5. 订货合同
cur.execute('DELETE FROM product_contracts')
product_contracts = [
    ('CT202606001', 'CNC加工中心x2', '西门子', 300000, '2026-06-01', '已生效'),
    ('CT202605002', '注塑机x2', '宁波海天', 170000, '2026-05-15', '已生效'),
    ('CT202606003', '焊接机器人x1', '上海ABB', 180000, '2026-06-20', '待签署'),
]
for pc in product_contracts:
    cur.execute('INSERT INTO product_contracts (contract_no, contract_terms, supplier, total_amount, sign_date, remark) VALUES (?,?,?,?,?,?)', pc)

# 6. 供货通知
cur.execute('DELETE FROM supply_plan_notices')
supply_plan_notices = [
    ('西门子中国', 'CNC加工中心', 'X500', '台', 2, '2026-07-15', 150000, '待确认'),
    ('宁波海天', '注塑机', 'ZS-300', '台', 2, '2026-06-25', 85000, '已确认'),
]
for dn in supply_plan_notices:
    cur.execute('INSERT INTO supply_plan_notices (supplier_name, material_name, spec_model, unit, supply_quantity, arrival_date, unit_price, remark) VALUES (?,?,?,?,?,?,?,?)', dn)

# 7. 计划跟踪
cur.execute('DELETE FROM plan_tracking')
plan_tracking = [
    ('DWG001', 'CNC加工中心', '台', '西门子', 3, 2, 2, '已到货', '合格', '已开票', '执行顺利'),
    ('DWG002', '注塑机', '台', '海天', 5, 2, 2, '已到货', '合格', '已开票', '执行顺利'),
    ('DWG006', '焊接机器人', '台', 'ABB', 0, 2, 0, '待采购', '-', '-', '未开始'),
]
for pt in plan_tracking:
    cur.execute('INSERT INTO plan_tracking (drawing_no, material_name, unit, supplier_name, current_stock, supply_quantity, arrived_quantity, purchase_status, quality_status, invoice_status, remark) VALUES (?,?,?,?,?,?,?,?,?,?,?)', pt)

# 8. 请检单
cur.execute('DELETE FROM inspection_requests')
inspection_requests = [
    ('2026-06-15', 'CNC加工中心', 'DWG001', 1, 1, '合格', '新设备到货检验'),
    ('2026-06-10', '数控机床', 'DWG004', 1, 2, '合格', '新设备到货检验'),
    ('2026-06-05', '激光切割机', 'DWG003', 1, 1, '待检', '维修后检验'),
]
for io in inspection_requests:
    cur.execute('INSERT INTO inspection_requests (arrival_date, component_name, drawing_no, per_unit_quantity, quantity, inspection_result, remark) VALUES (?,?,?,?,?,?,?)', io)

# 9. 部门费用明细
cur.execute('DELETE FROM department_expenses')
department_expenses = [
    ('设备维护费', 5000, '2026-06-10', '张三', today),
    ('办公费用', 2000, '2026-06-15', '李四', today),
    ('差旅费用', 3500, '2026-06-18', '赵六', today),
    ('原材料采购', 25000, '2026-06-20', '周八', today),
]
for de in department_expenses:
    cur.execute('INSERT INTO department_expenses (expense_name, expense_amount, occur_date, recorder, record_date) VALUES (?,?,?,?,?)', de)

# 10. 质量整改
cur.execute('DELETE FROM quality_rectification')
quality_rectification = [
    ('QR202606001', '产品表面瑕疵', '更换批次，加强质检', '2026-06-10', '2026-06-11', '2026-06-15', '已整改完成', '陈强'),
    ('QR202606002', '交货延迟', '优化物流安排', '2026-06-05', '2026-06-06', '2026-06-10', '已整改完成', '刘洋'),
]
for qr in quality_rectification:
    cur.execute('INSERT INTO quality_rectification (quality_no, reason_analysis, measures, execute_date, send_date, receive_date, receive_feedback, supplier_signature) VALUES (?,?,?,?,?,?,?,?)', qr)

# 11. 不合格品处理
cur.execute('DELETE FROM unqualified_notices')
unqualified_notices = [
    ('宁波海天', 'QR202606001', '退货处理', '2026-06-12', '2026-06-15', '王五'),
    ('深圳极光创新', 'QR202606002', '让步接收', '2026-06-08', '2026-06-10', '王五'),
]
for un in unqualified_notices:
    cur.execute('INSERT INTO unqualified_notices (supplier_name, quality_no, department_opinion, return_date, handle_date, manager_signature) VALUES (?,?,?,?,?,?)', un)

# 12. 成本分析
cur.execute('DELETE FROM cost_analyses')
cost_analyses = [
    ('西门子', 'CNC加工中心', 300000, 2, 150000, today),
    ('海天', '注塑机', 170000, 2, 85000, today),
    ('ABB', '焊接机器人', 180000, 1, 180000, today),
]
for ca in cost_analyses:
    cur.execute('INSERT INTO cost_analyses (supplier, product_name, total_amount, quantity, unit_price, analysis_date) VALUES (?,?,?,?,?,?)', ca)

# 13. 质量业绩分析
cur.execute('DELETE FROM quality_performances')
quality_performances = [
    ('西门子', '赵六', 'CNC加工中心', 10, 10, 0, 100, 100, 98, 'A', today),
    ('海天', '赵六', '注塑机', 10, 9, 1, 90, 89, 92, 'B', today),
    ('沈阳机床', '郑十', '数控机床', 8, 8, 0, 100, 100, 95, 'A', today),
    ('极光创新', '郑十', '3D打印机', 5, 4, 1, 80, 75, 88, 'B', today),
    ('ABB', '周八', '焊接机器人', 3, 3, 0, 100, 100, 99, 'A', today),
]
for qp in quality_performances:
    cur.execute('INSERT INTO quality_performances (supplier, buyer, product_name, order_quantity, arrival_quantity, unqualified_quantity, compliance_rate, qualified_rate, score, level, analysis_date) VALUES (?,?,?,?,?,?,?,?,?,?,?)', qp)

# 14. 车间生产计划
cur.execute('DELETE FROM workshop_plans')
workshop_plans = [
    ('DWG001', 'X500', '精密零件加工', 500, '件', 'A车间', '2026-06-25'),
    ('DWG002', 'ZS-300', '塑料件注塑', 800, '件', 'B车间', '2026-06-24'),
    ('DWG004', 'TK-45', '金属件加工', 300, '件', 'A车间', '2026-06-28'),
]
for wp in workshop_plans:
    cur.execute('INSERT INTO workshop_plans (drawing_no, model, product_name, quantity, unit, workshop_name, plan_date) VALUES (?,?,?,?,?,?,?)', wp)

conn.commit()
conn.close()
print('✅ 所有模块数据填充完成！')