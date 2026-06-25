import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print('正在填充数据...')

# 设备管理 - 设备基本信息
cur.execute('DELETE FROM device_info')
device_info = [
    ('DEV001', 'CNC加工中心', 'SUP001', '型号X500', 150000, '德国西门子', '2024-01-15', '正常', '精密零件加工'),
    ('DEV002', '注塑机', 'SUP002', '型号ZS-300', 85000, '海天机械', '2023-06-20', '正常', '塑料件注塑'),
    ('DEV003', '激光切割机', 'SUP001', '型号LC-6000', 220000, '德国通快', '2024-03-10', '维修中', '金属板材切割'),
    ('DEV004', '数控机床', 'SUP003', '型号TK-45', 95000, '沈阳机床', '2022-11-05', '正常', '金属零件加工'),
    ('DEV005', '3D打印机', 'SUP004', '型号FDM-500', 45000, '极光创新', '2024-05-20', '正常', '快速原型制作'),
]
for dev in device_info:
    cur.execute('INSERT INTO device_info VALUES (?,?,?,?,?,?,?,?,?)', dev)

# 设备库存
cur.execute('DELETE FROM device_stock')
device_stock = [
    ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好'),
    ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好'),
    ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修'),
    ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好'),
    ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好'),
]
for stock in device_stock:
    cur.execute('INSERT INTO device_stock VALUES (?,?,?,?,?,?,?)', stock)

# 供应商档案
cur.execute('DELETE FROM suppliers')
suppliers = [
    ('SUP001', '西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
    ('SUP002', '宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
    ('SUP003', '沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
    ('SUP004', '深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
    ('SUP005', '上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
]
for sup in suppliers:
    cur.execute('INSERT INTO suppliers VALUES (?,?,?,?,?,?,?,?,?,?)', sup)

# 供应商产品
cur.execute('DELETE FROM supplier_products')
supplier_products = [
    ('SUP001', 'DEV001', 'CNC加工中心', '型号X500', 150000, '现货', '2026-12-31'),
    ('SUP001', 'DEV003', '激光切割机', '型号LC-6000', 220000, '现货', '2026-12-31'),
    ('SUP002', 'DEV002', '注塑机', '型号ZS-300', 85000, '现货', '2026-12-31'),
    ('SUP003', 'DEV004', '数控机床', '型号TK-45', 95000, '现货', '2026-12-31'),
    ('SUP004', 'DEV005', '3D打印机', '型号FDM-500', 45000, '现货', '2026-12-31'),
]
for sp in supplier_products:
    cur.execute('INSERT INTO supplier_products VALUES (?,?,?,?,?,?,?)', sp)

# 评价参数
cur.execute('DELETE FROM quality_eval_params')
eval_params = [
    ('P001', '产品质量', 30, '产品合格率'),
    ('P002', '交货准时', 25, '按时交货率'),
    ('P003', '服务态度', 20, '售后服务质量'),
    ('P004', '价格竞争力', 15, '价格合理性'),
    ('P005', '技术支持', 10, '技术支持能力'),
]
for ep in eval_params:
    cur.execute('INSERT INTO quality_eval_params VALUES (?,?,?,?)', ep)

# 采购计划
cur.execute('DELETE FROM purchase_plans')
purchase_plans = [
    ('PP001', '2026-Q3', '设备采购', 500000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP002', '2026-Q3', '原材料采购', 300000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP003', '2026-Q4', '设备采购', 600000, '2026-10-01', '2026-12-31', '待审批'),
]
for pp in purchase_plans:
    cur.execute('INSERT INTO purchase_plans VALUES (?,?,?,?,?,?,?)', pp)

# 订货合同
cur.execute('DELETE FROM product_contracts')
purchase_contracts = [
    ('CT001', 'SUP001', '西门子中国', '2026-06-01', 300000, 'CNC加工中心x2', '已生效', '2026-07-31', '张三'),
    ('CT002', 'SUP002', '宁波海天', '2026-05-15', 170000, '注塑机x2', '已生效', '2026-06-30', '赵六'),
    ('CT003', 'SUP005', '上海ABB', '2026-06-20', 180000, '焊接机器人x1', '待签署', '2026-08-31', '周八'),
]
for pc in purchase_contracts:
    cur.execute('INSERT INTO product_contracts VALUES (?,?,?,?,?,?,?,?,?)', pc)

# 供货通知
cur.execute('DELETE FROM supply_plan_notices')
delivery_notices = [
    ('DN001', 'CT001', 'SUP001', '西门子中国', 'CNC加工中心x2', '2026-07-15', '待确认', '张三'),
    ('DN002', 'CT002', 'SUP002', '宁波海天', '注塑机x2', '2026-06-25', '已确认', '赵六'),
]
for dn in delivery_notices:
    cur.execute('INSERT INTO supply_plan_notices VALUES (?,?,?,?,?,?,?,?)', dn)

# 计划跟踪
cur.execute('DELETE FROM plan_tracking')
plan_tracking = [
    ('PP001', '设备采购', '2026-Q3', 500000, 300000, 60, '执行顺利'),
    ('PP002', '原材料采购', '2026-Q3', 300000, 250000, 83, '执行顺利'),
    ('PP003', '设备采购', '2026-Q4', 600000, 0, 0, '未开始'),
]
for pt in plan_tracking:
    cur.execute('INSERT INTO plan_tracking VALUES (?,?,?,?,?,?,?)', pt)

# 请检单
cur.execute('DELETE FROM inspection_requests')
inspection_orders = [
    ('IO001', 'DEV001', 'CNC加工中心', '2026-06-15', '新设备到货检验', '合格', '王五'),
    ('IO002', 'DEV004', '数控机床', '2026-06-10', '新设备到货检验', '合格', '王五'),
    ('IO003', 'DEV003', '激光切割机', '2026-06-05', '维修后检验', '待检', '吴九'),
]
for io in inspection_orders:
    cur.execute('INSERT INTO inspection_requests VALUES (?,?,?,?,?,?,?)', io)

# 费用明细
cur.execute('DELETE FROM department_expenses')
expense_details = [
    ('2026-06', '技术部', '设备维护', 5000, 'CNC加工中心保养'),
    ('2026-06', '财务部', '办公费用', 2000, '办公用品采购'),
    ('2026-06', '采购部', '差旅费用', 3500, '供应商考察'),
    ('2026-06', '生产部', '原材料', 25000, '本月原材料采购'),
]
for ed in expense_details:
    cur.execute('INSERT INTO department_expenses VALUES (?,?,?,?,?)', ed)

# 质量整改
cur.execute('DELETE FROM quality_rectification')
quality_corrections = [
    ('QC001', 'SUP002', '宁波海天', '产品表面瑕疵', '2026-06-10', '已整改', '吴九', '已完成整改'),
    ('QC002', 'SUP004', '极光创新', '交货延迟', '2026-06-05', '已整改', '吴九', '已完成整改'),
]
for qc in quality_corrections:
    cur.execute('INSERT INTO quality_rectification VALUES (?,?,?,?,?,?,?,?)', qc)

# 不合格品
cur.execute('DELETE FROM unqualified_notices')
nonconforming_items = [
    ('NCI001', 'DEV002', '注塑机零件', '尺寸偏差', '2026-06-12', '退货', '赵六', '已退回供应商'),
    ('NCI002', '原材料', '铝合金板材', '厚度不符', '2026-06-08', '让步接收', '周八', '经检验可使用'),
]
for nci in nonconforming_items:
    cur.execute('INSERT INTO unqualified_notices VALUES (?,?,?,?,?,?,?,?)', nci)

# 成本分析
cur.execute('DELETE FROM cost_analyses')
cost_analysis = [
    ('2026-06', '设备采购', 350000, 330000, 20000, '成本节约'),
    ('2026-06', '原材料采购', 250000, 260000, -10000, '价格上涨'),
    ('2026-05', '设备采购', 280000, 275000, 5000, '成本节约'),
]
for ca in cost_analysis:
    cur.execute('INSERT INTO cost_analyses VALUES (?,?,?,?,?,?)', ca)

# 质量业绩
cur.execute('DELETE FROM quality_performances')
quality_analysis = [
    ('2026-06', 'SUP001', '西门子', 98, 'A', '优秀'),
    ('2026-06', 'SUP002', '海天', 92, 'B', '良好'),
    ('2026-06', 'SUP003', '沈阳机床', 95, 'A', '优秀'),
    ('2026-06', 'SUP004', '极光创新', 88, 'B', '良好'),
    ('2026-06', 'SUP005', 'ABB', 99, 'A', '优秀'),
]
for qa in quality_analysis:
    cur.execute('INSERT INTO quality_performances VALUES (?,?,?,?,?,?)', qa)

# 生产计划
cur.execute('DELETE FROM workshop_plans')
production_plans = [
    ('PP001', 'A车间', '精密零件加工', '2026-06-20', '2026-06-25', 500, 420, 84),
    ('PP002', 'B车间', '塑料件注塑', '2026-06-18', '2026-06-24', 800, 750, 94),
    ('PP003', 'A车间', '金属件加工', '2026-06-22', '2026-06-28', 300, 0, 0),
]
for pp in production_plans:
    cur.execute('INSERT INTO workshop_plans VALUES (?,?,?,?,?,?,?,?)', pp)

conn.commit()
conn.close()
print('✅ 设备管理和采购供应管理数据填充完成！')