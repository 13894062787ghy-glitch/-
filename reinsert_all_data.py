import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

# 清空现有数据（保留用户表）
tables_to_clear = [
    'salary_info', 'device_info', 'device_stock', 'device_inout', 'device_purchase',
    'suppliers', 'supplier_products', 'buyer_evaluations', 'reserve_quota', 
    'quality_eval_params', 'purchase_plans', 'product_contracts', 'supply_plan_notices',
    'plan_tracking', 'inspection_requests', 'department_expenses', 'quality_rectification',
    'unqualified_notices', 'cost_analyses', 'quality_performances', 'workshop_plans',
    'attendance', 'leave_requests', 'reimbursements'
]

for table in tables_to_clear:
    cur.execute(f'DELETE FROM {table}')
    cur.execute(f"DELETE FROM sqlite_sequence WHERE name='{table}'")

# ========== 工资管理 ==========
salary_data = [
    ('SAL001', 'EMP001', '张三', 'D001', '技术部', '2026', '06', 15000, 2000, 17000, 3000, 500, 0, 50, 800, 2000, 1200, 300, 450, 150, 20500, 16000),
    ('SAL002', 'EMP002', '李四', 'D002', '财务部', '2026', '06', 12000, 1800, 13800, 2500, 300, 0, 50, 600, 1500, 960, 240, 360, 120, 16600, 13420),
    ('SAL003', 'EMP003', '王五', 'D003', '人事部', '2026', '06', 13000, 2200, 15200, 2800, 400, 0, 50, 700, 1600, 1040, 260, 390, 130, 18450, 14930),
    ('SAL004', 'EMP004', '赵六', 'D004', '采购部', '2026', '06', 8000, 1000, 9000, 1500, 200, 0, 50, 400, 800, 640, 160, 240, 80, 10950, 9030),
    ('SAL005', 'EMP005', '孙七', 'D005', '生产部', '2026', '06', 9000, 1500, 10500, 1800, 250, 0, 50, 500, 900, 720, 180, 270, 90, 12650, 10590),
]
for sal in salary_data:
    cur.execute('INSERT INTO salary_info VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', sal)

# ========== 设备管理 ==========
device_info = [
    ('DEV001', 'CNC加工中心', 'SUP001', '型号X500', 150000, '德国西门子', '2024-01-15', '正常', '精密零件加工'),
    ('DEV002', '注塑机', 'SUP002', '型号ZS-300', 85000, '海天机械', '2023-06-20', '正常', '塑料件注塑'),
    ('DEV003', '激光切割机', 'SUP001', '型号LC-6000', 220000, '德国通快', '2024-03-10', '维修中', '金属板材切割'),
    ('DEV004', '数控机床', 'SUP003', '型号TK-45', 95000, '沈阳机床', '2022-11-05', '正常', '金属零件加工'),
    ('DEV005', '3D打印机', 'SUP004', '型号FDM-500', 45000, '极光创新', '2024-05-20', '正常', '快速原型制作'),
]
for dev in device_info:
    cur.execute('INSERT INTO device_info VALUES (?,?,?,?,?,?,?,?,?)', dev)

device_stock = [
    ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好'),
    ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好'),
    ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修'),
    ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好'),
    ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好'),
]
for stock in device_stock:
    cur.execute('INSERT INTO device_stock VALUES (?,?,?,?,?,?,?)', stock)

today = datetime.date.today()
device_inout = [
    ('DEV001', 'CNC加工中心', '入库', '仓库管理员', 1, '供应商', 'A车间', '张三', (today - datetime.timedelta(days=5)).strftime('%Y-%m-%d'), '新设备入库'),
    ('DEV002', '注塑机', '出库', '生产部', 1, '仓库', 'B车间', '李四', (today - datetime.timedelta(days=3)).strftime('%Y-%m-%d'), '领用生产'),
    ('DEV003', '激光切割机', '出库', '维修部', 1, 'A车间', '维修车间', '王五', (today - datetime.timedelta(days=2)).strftime('%Y-%m-%d'), '送修'),
    ('DEV004', '数控机床', '入库', '仓库管理员', 2, '供应商', '仓库', '赵六', (today - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), '新设备入库'),
    ('DEV005', '3D打印机', '出库', '研发部', 1, '仓库', '研发部', '孙七', today.strftime('%Y-%m-%d'), '研发领用'),
]
for io in device_inout:
    cur.execute('INSERT INTO device_inout VALUES (?,?,?,?,?,?,?,?,?,?)', io)

device_purchase = [
    ('PCK001', 'DEV006', '焊接机器人', 'ABB', 2, 180000, '2026-07-01', '待采购', '自动化生产线'),
    ('PCK002', 'DEV007', '检测设备', '三丰', 1, 120000, '2026-07-15', '已下单', '质量检测'),
    ('PCK003', 'DEV008', '空压机', '阿特拉斯', 3, 45000, '2026-08-01', '待采购', '车间供气'),
    ('PCK004', 'DEV009', '冷却系统', '约克', 1, 80000, '2026-06-20', '已到货', '设备冷却'),
]
for pck in device_purchase:
    cur.execute('INSERT INTO device_purchase VALUES (?,?,?,?,?,?,?,?,?)', pck)

# ========== 采购供应管理 ==========
suppliers = [
    ('SUP001', '西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
    ('SUP002', '宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
    ('SUP003', '沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
    ('SUP004', '深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
    ('SUP005', '上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
]
for sup in suppliers:
    cur.execute('INSERT INTO suppliers VALUES (?,?,?,?,?,?,?,?,?,?)', sup)

supplier_products = [
    ('SUP001', 'DEV001', 'CNC加工中心', '型号X500', 150000, '现货', '2026-12-31'),
    ('SUP001', 'DEV003', '激光切割机', '型号LC-6000', 220000, '现货', '2026-12-31'),
    ('SUP002', 'DEV002', '注塑机', '型号ZS-300', 85000, '现货', '2026-12-31'),
    ('SUP003', 'DEV004', '数控机床', '型号TK-45', 95000, '现货', '2026-12-31'),
    ('SUP004', 'DEV005', '3D打印机', '型号FDM-500', 45000, '现货', '2026-12-31'),
]
for sp in supplier_products:
    cur.execute('INSERT INTO supplier_products VALUES (?,?,?,?,?,?,?)', sp)

buyer_evaluations = [
    ('BUY001', '赵六', '2026-06', 95, '采购及时，成本控制良好', '王五'),
    ('BUY002', '郑十', '2026-06', 88, '工作认真，有待提升', '王五'),
    ('BUY003', '周八', '2026-06', 98, '优秀采购经理', '王五'),
]
for be in buyer_evaluations:
    cur.execute('INSERT INTO buyer_evaluations VALUES (?,?,?,?,?,?)', be)

reserve_quota = [
    ('DEV001', 'CNC加工中心', 3, 1, 5, 'A类'),
    ('DEV002', '注塑机', 5, 2, 8, 'A类'),
    ('DEV003', '激光切割机', 1, 1, 2, 'B类'),
    ('DEV004', '数控机床', 4, 1, 6, 'A类'),
    ('DEV005', '3D打印机', 2, 1, 3, 'C类'),
]
for rq in reserve_quota:
    cur.execute('INSERT INTO reserve_quota VALUES (?,?,?,?,?,?)', rq)

eval_params = [
    ('P001', '产品质量', 30, '产品合格率'),
    ('P002', '交货准时', 25, '按时交货率'),
    ('P003', '服务态度', 20, '售后服务质量'),
    ('P004', '价格竞争力', 15, '价格合理性'),
    ('P005', '技术支持', 10, '技术支持能力'),
]
for ep in eval_params:
    cur.execute('INSERT INTO quality_eval_params VALUES (?,?,?,?)', ep)

purchase_plans = [
    ('PP001', '2026-Q3', '设备采购', 500000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP002', '2026-Q3', '原材料采购', 300000, '2026-07-01', '2026-09-30', '执行中'),
    ('PP003', '2026-Q4', '设备采购', 600000, '2026-10-01', '2026-12-31', '待审批'),
]
for pp in purchase_plans:
    cur.execute('INSERT INTO purchase_plans VALUES (?,?,?,?,?,?,?)', pp)

purchase_contracts = [
    ('CT001', 'SUP001', '西门子中国', '2026-06-01', 300000, 'CNC加工中心x2', '已生效', '2026-07-31', '张三'),
    ('CT002', 'SUP002', '宁波海天', '2026-05-15', 170000, '注塑机x2', '已生效', '2026-06-30', '赵六'),
    ('CT003', 'SUP005', '上海ABB', '2026-06-20', 180000, '焊接机器人x1', '待签署', '2026-08-31', '周八'),
]
for pc in purchase_contracts:
    cur.execute('INSERT INTO product_contracts VALUES (?,?,?,?,?,?,?,?,?)', pc)

delivery_notices = [
    ('DN001', 'CT001', 'SUP001', '西门子中国', 'CNC加工中心x2', '2026-07-15', '待确认', '张三'),
    ('DN002', 'CT002', 'SUP002', '宁波海天', '注塑机x2', '2026-06-25', '已确认', '赵六'),
]
for dn in delivery_notices:
    cur.execute('INSERT INTO supply_plan_notices VALUES (?,?,?,?,?,?,?,?)', dn)

plan_tracking = [
    ('PP001', '设备采购', '2026-Q3', 500000, 300000, 60, '执行顺利'),
    ('PP002', '原材料采购', '2026-Q3', 300000, 250000, 83, '执行顺利'),
    ('PP003', '设备采购', '2026-Q4', 600000, 0, 0, '未开始'),
]
for pt in plan_tracking:
    cur.execute('INSERT INTO plan_tracking VALUES (?,?,?,?,?,?,?)', pt)

inspection_orders = [
    ('IO001', 'DEV001', 'CNC加工中心', '2026-06-15', '新设备到货检验', '合格', '王五'),
    ('IO002', 'DEV004', '数控机床', '2026-06-10', '新设备到货检验', '合格', '王五'),
    ('IO003', 'DEV003', '激光切割机', '2026-06-05', '维修后检验', '待检', '吴九'),
]
for io in inspection_orders:
    cur.execute('INSERT INTO inspection_requests VALUES (?,?,?,?,?,?,?)', io)

expense_details = [
    ('2026-06', '技术部', '设备维护', 5000, 'CNC加工中心保养'),
    ('2026-06', '财务部', '办公费用', 2000, '办公用品采购'),
    ('2026-06', '采购部', '差旅费用', 3500, '供应商考察'),
    ('2026-06', '生产部', '原材料', 25000, '本月原材料采购'),
]
for ed in expense_details:
    cur.execute('INSERT INTO department_expenses VALUES (?,?,?,?,?)', ed)

quality_corrections = [
    ('QC001', 'SUP002', '宁波海天', '产品表面瑕疵', '2026-06-10', '已整改', '吴九', '已完成整改'),
    ('QC002', 'SUP004', '极光创新', '交货延迟', '2026-06-05', '已整改', '吴九', '已完成整改'),
]
for qc in quality_corrections:
    cur.execute('INSERT INTO quality_rectification VALUES (?,?,?,?,?,?,?,?)', qc)

nonconforming_items = [
    ('NCI001', 'DEV002', '注塑机零件', '尺寸偏差', '2026-06-12', '退货', '赵六', '已退回供应商'),
    ('NCI002', '原材料', '铝合金板材', '厚度不符', '2026-06-08', '让步接收', '周八', '经检验可使用'),
]
for nci in nonconforming_items:
    cur.execute('INSERT INTO unqualified_notices VALUES (?,?,?,?,?,?,?,?)', nci)

cost_analysis = [
    ('2026-06', '设备采购', 350000, 330000, 20000, '成本节约'),
    ('2026-06', '原材料采购', 250000, 260000, -10000, '价格上涨'),
    ('2026-05', '设备采购', 280000, 275000, 5000, '成本节约'),
]
for ca in cost_analysis:
    cur.execute('INSERT INTO cost_analyses VALUES (?,?,?,?,?,?)', ca)

quality_analysis = [
    ('2026-06', 'SUP001', '西门子', 98, 'A', '优秀'),
    ('2026-06', 'SUP002', '海天', 92, 'B', '良好'),
    ('2026-06', 'SUP003', '沈阳机床', 95, 'A', '优秀'),
    ('2026-06', 'SUP004', '极光创新', 88, 'B', '良好'),
    ('2026-06', 'SUP005', 'ABB', 99, 'A', '优秀'),
]
for qa in quality_analysis:
    cur.execute('INSERT INTO quality_performances VALUES (?,?,?,?,?,?)', qa)

production_plans = [
    ('PP001', 'A车间', '精密零件加工', '2026-06-20', '2026-06-25', 500, 420, 84),
    ('PP002', 'B车间', '塑料件注塑', '2026-06-18', '2026-06-24', 800, 750, 94),
    ('PP003', 'A车间', '金属件加工', '2026-06-22', '2026-06-28', 300, 0, 0),
]
for pp in production_plans:
    cur.execute('INSERT INTO workshop_plans VALUES (?,?,?,?,?,?,?,?)', pp)

# ========== 人力资源管理 ==========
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
    cur.execute('INSERT OR REPLACE INTO employees VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', emp)

attendance_data = []
for i in range(1, 9):
    for day_offset in range(7):
        date = (today - datetime.timedelta(days=day_offset)).strftime('%Y-%m-%d')
        status = '正常' if day_offset % 3 != 0 else ('迟到' if day_offset % 5 == 0 else '正常')
        attendance_data.append((
            f'EMP00{i}', ['张三', '李四', '王五', '赵六', '孙七', '周八', '吴九', '郑十'][i-1],
            date, '08:30' if status == '正常' else '09:15', '17:30', status,
            0 if status == '正常' else 45, 0, 0 if day_offset % 4 != 0 else 2, ''
        ))
for att in attendance_data:
    cur.execute('INSERT INTO attendance VALUES (?,?,?,?,?,?,?,?,?,?)', att)

leave_requests = [
    ('EMP001', '张三', '事假', '2026-06-25', '2026-06-26', 2, '家中有事需要处理', '已批准', '王五', '2026-06-20', '批准'),
    ('EMP003', '王五', '年假', '2026-07-01', '2026-07-05', 5, '年度休假', '待审批', '', '', ''),
    ('EMP005', '孙七', '病假', '2026-06-22', '2026-06-22', 1, '感冒发烧', '已批准', '王五', '2026-06-21', '批准'),
    ('EMP007', '吴九', '事假', '2026-06-28', '2026-06-28', 1, '家庭聚会', '已拒绝', '王五', '2026-06-20', '工作繁忙，暂不批准'),
    ('EMP002', '李四', '调休', '2026-06-24', '2026-06-24', 1, '周末加班调休', '待审批', '', '', ''),
]
for lr in leave_requests:
    cur.execute('INSERT INTO leave_requests VALUES (?,?,?,?,?,?,?,?,?,?,?)', lr)

reimbursements = [
    ('EMP001', '张三', '交通费', 280.00, '2026-06-20', '出差交通费报销', '已批准', '李四', '2026-06-21', 280.00, '同意报销'),
    ('EMP004', '赵六', '餐饮费', 156.00, '2026-06-19', '客户招待费用', '待审批', '', '', 0, ''),
    ('EMP006', '周八', '办公用品', 320.50, '2026-06-18', '购买办公文具', '已批准', '李四', '2026-06-19', 320.50, '同意报销'),
    ('EMP008', '郑十', '通讯费', 100.00, '2026-06-15', '手机话费报销', '已拒绝', '李四', '2026-06-16', 0, '超出报销标准'),
    ('EMP002', '李四', '差旅费', 1580.00, '2026-06-10', '外地出差费用', '已批准', '王五', '2026-06-12', 1580.00, '同意报销'),
]
for re in reimbursements:
    cur.execute('INSERT INTO reimbursements VALUES (?,?,?,?,?,?,?,?,?,?,?)', re)

conn.commit()
conn.close()
print('✅ 所有模块示例数据填充完成！')