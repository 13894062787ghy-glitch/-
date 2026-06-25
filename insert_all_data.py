import sqlite3
import datetime

def insert_all_sample_data():
    conn = sqlite3.connect('management.db')
    cur = conn.cursor()
    
    # ========== 工资管理 ==========
    salary_data = [
        ('SAL001', 'EMP001', '张三', 'D001', '技术部', '2026', '06', 15000, 2000, 17000, 3000, 500, 0, 50, 800, 2000, 1200, 300, 450, 150, 20500, 16000),
        ('SAL002', 'EMP002', '李四', 'D002', '财务部', '2026', '06', 12000, 1800, 13800, 2500, 300, 0, 50, 600, 1500, 960, 240, 360, 120, 16600, 13420),
        ('SAL003', 'EMP003', '王五', 'D003', '人事部', '2026', '06', 13000, 2200, 15200, 2800, 400, 0, 50, 700, 1600, 1040, 260, 390, 130, 18450, 14930),
        ('SAL004', 'EMP004', '赵六', 'D004', '采购部', '2026', '06', 8000, 1000, 9000, 1500, 200, 0, 50, 400, 800, 640, 160, 240, 80, 10950, 9030),
        ('SAL005', 'EMP005', '孙七', 'D005', '生产部', '2026', '06', 9000, 1500, 10500, 1800, 250, 0, 50, 500, 900, 720, 180, 270, 90, 12650, 10590),
    ]
    
    for sal in salary_data:
        try:
            cur.execute('INSERT OR IGNORE INTO salary_info (salary_no, employee_no, employee_name, dept_no, dept_name, salary_year, salary_month, post_salary, seniority_salary, fixed_total, performance_salary, overtime_salary, deduction_salary, child_subsidy, housing_subsidy, housing_fund, pension, unemployment, medical, tax, gross_salary, net_salary) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', sal)
        except:
            pass
    
    # ========== 设备管理 - 设备基本信息 ==========
    device_info = [
        ('DEV001', 'CNC加工中心', 'SUP001', '型号X500', 150000, '德国西门子', '2024-01-15', '正常', '用于精密零件加工'),
        ('DEV002', '注塑机', 'SUP002', '型号ZS-300', 85000, '海天机械', '2023-06-20', '正常', '塑料件注塑'),
        ('DEV003', '激光切割机', 'SUP001', '型号LC-6000', 220000, '德国通快', '2024-03-10', '维修中', '金属板材切割'),
        ('DEV004', '数控机床', 'SUP003', '型号TK-45', 95000, '沈阳机床', '2022-11-05', '正常', '金属零件加工'),
        ('DEV005', '3D打印机', 'SUP004', '型号FDM-500', 45000, '极光创新', '2024-05-20', '正常', '快速原型制作'),
    ]
    
    for dev in device_info:
        try:
            cur.execute('INSERT OR IGNORE INTO device_info (device_code, device_name, supplier_code, spec_model, unit_price, manufacturer, purchase_date, status, remark) VALUES (?,?,?,?,?,?,?,?,?)', dev)
        except:
            pass
    
    # ========== 设备管理 - 设备库存 ==========
    device_stock = [
        ('DEV001', 'CNC加工中心', 3, '正常', 1, 'A车间-01工位', '运行良好'),
        ('DEV002', '注塑机', 5, '正常', 2, 'B车间-03工位', '运行良好'),
        ('DEV003', '激光切割机', 1, '维修中', 1, '维修车间', '待维修'),
        ('DEV004', '数控机床', 4, '正常', 1, 'A车间-05工位', '运行良好'),
        ('DEV005', '3D打印机', 2, '正常', 1, '研发部', '运行良好'),
    ]
    
    for stock in device_stock:
        try:
            cur.execute('INSERT OR IGNORE INTO device_stock (device_code, device_name, quantity, device_status, min_stock, location, remark) VALUES (?,?,?,?,?,?,?)', stock)
        except:
            pass
    
    # ========== 设备管理 - 出入库记录 ==========
    today = datetime.date.today()
    device_inout = [
        ('DEV001', 'CNC加工中心', '入库', '仓库管理员', 1, '供应商', 'A车间', '张三', (today - datetime.timedelta(days=5)).strftime('%Y-%m-%d'), '新设备入库'),
        ('DEV002', '注塑机', '出库', '生产部', 1, '仓库', 'B车间', '李四', (today - datetime.timedelta(days=3)).strftime('%Y-%m-%d'), '领用生产'),
        ('DEV003', '激光切割机', '出库', '维修部', 1, 'A车间', '维修车间', '王五', (today - datetime.timedelta(days=2)).strftime('%Y-%m-%d'), '送修'),
        ('DEV004', '数控机床', '入库', '仓库管理员', 2, '供应商', '仓库', '赵六', (today - datetime.timedelta(days=1)).strftime('%Y-%m-%d'), '新设备入库'),
        ('DEV005', '3D打印机', '出库', '研发部', 1, '仓库', '研发部', '孙七', today.strftime('%Y-%m-%d'), '研发领用'),
    ]
    
    for io in device_inout:
        try:
            cur.execute('INSERT INTO device_inout (device_code, device_name, operation_type, recipient, quantity, source, destination, handler, operation_date, remark) VALUES (?,?,?,?,?,?,?,?,?,?)', io)
        except:
            pass
    
    # ========== 设备管理 - 采购清单 ==========
    device_purchase = [
        ('PCK001', 'DEV006', '焊接机器人', 'ABB', 2, 180000, '2026-07-01', '待采购', '自动化生产线'),
        ('PCK002', 'DEV007', '检测设备', '三丰', 1, 120000, '2026-07-15', '已下单', '质量检测'),
        ('PCK003', 'DEV008', '空压机', '阿特拉斯', 3, 45000, '2026-08-01', '待采购', '车间供气'),
        ('PCK004', 'DEV009', '冷却系统', '约克', 1, 80000, '2026-06-20', '已到货', '设备冷却'),
    ]
    
    for pck in device_purchase:
        try:
            cur.execute('INSERT OR IGNORE INTO device_purchase (purchase_no, device_code, device_name, supplier, quantity, unit_price, plan_date, status, remark) VALUES (?,?,?,?,?,?,?,?,?)', pck)
        except:
            pass
    
    # ========== 采购供应管理 - 供应商档案 ==========
    suppliers = [
        ('SUP001', '西门子中国有限公司', '张经理', '李明', '010-12345678', '100000', '010-12345679', '北京市朝阳区望京科技园', '外资', 'ISO9001'),
        ('SUP002', '宁波海天集团', '王总监', '陈强', '0574-87654321', '315000', '0574-87654322', '浙江省宁波市北仑区', '民营', 'ISO9001'),
        ('SUP003', '沈阳机床股份有限公司', '李总', '张伟', '024-23456789', '110000', '024-23456790', '辽宁省沈阳市铁西区', '国企', 'ISO9001'),
        ('SUP004', '深圳极光创新科技', '赵经理', '刘洋', '0755-34567890', '518000', '0755-34567891', '广东省深圳市南山区', '民营', 'ISO14001'),
        ('SUP005', '上海ABB工程有限公司', '孙总监', '周涛', '021-45678901', '200000', '021-45678902', '上海市浦东新区', '外资', 'ISO9001'),
    ]
    
    for sup in suppliers:
        try:
            cur.execute('INSERT OR IGNORE INTO suppliers (supplier_code, supplier_name, contact_person, principal, phone, zip_code, fax, address, supplier_type, quality_system) VALUES (?,?,?,?,?,?,?,?,?,?)', sup)
        except:
            pass
    
    # ========== 采购供应管理 - 供应商产品 ==========
    supplier_products = [
        ('SUP001', 'DEV001', 'CNC加工中心', '型号X500', 150000, '现货', '2026-12-31'),
        ('SUP001', 'DEV003', '激光切割机', '型号LC-6000', 220000, '现货', '2026-12-31'),
        ('SUP002', 'DEV002', '注塑机', '型号ZS-300', 85000, '现货', '2026-12-31'),
        ('SUP003', 'DEV004', '数控机床', '型号TK-45', 95000, '现货', '2026-12-31'),
        ('SUP004', 'DEV005', '3D打印机', '型号FDM-500', 45000, '现货', '2026-12-31'),
    ]
    
    for sp in supplier_products:
        try:
            cur.execute('INSERT OR IGNORE INTO supplier_products (supplier_code, product_code, product_name, spec_model, unit_price, stock_status, validity_date) VALUES (?,?,?,?,?,?,?)', sp)
        except:
            pass
    
    # ========== 采购供应管理 - 采购员档案 ==========
    buyers = [
        ('BUY001', '赵六', '采购部', '13800138004', '中级', '负责设备采购', 5, '良好'),
        ('BUY002', '郑十', '采购部', '13800138008', '初级', '负责办公用品采购', 2, '良好'),
        ('BUY003', '周八', '采购部', '13800138006', '高级', '负责原材料采购', 8, '优秀'),
    ]
    
    for buy in buyers:
        try:
            cur.execute('INSERT OR IGNORE INTO buyers (buyer_code, buyer_name, department, phone, level, responsibility, experience_years, performance) VALUES (?,?,?,?,?,?,?,?)', buy)
        except:
            pass
    
    # ========== 采购供应管理 - 采购员评价 ==========
    buyer_evaluations = [
        ('BUY001', '赵六', '2026-06', 95, '采购及时，成本控制良好', '王五'),
        ('BUY002', '郑十', '2026-06', 88, '工作认真，有待提升', '王五'),
        ('BUY003', '周八', '2026-06', 98, '优秀采购经理', '王五'),
    ]
    
    for be in buyer_evaluations:
        try:
            cur.execute('INSERT INTO buyer_evaluations (buyer_code, buyer_name, evaluation_month, score, comment, evaluator) VALUES (?,?,?,?,?,?)', be)
        except:
            pass
    
    # ========== 采购供应管理 - 储备定额 ==========
    reserve_quota = [
        ('DEV001', 'CNC加工中心', 3, 1, 5, 'A类'),
        ('DEV002', '注塑机', 5, 2, 8, 'A类'),
        ('DEV003', '激光切割机', 1, 1, 2, 'B类'),
        ('DEV004', '数控机床', 4, 1, 6, 'A类'),
        ('DEV005', '3D打印机', 2, 1, 3, 'C类'),
    ]
    
    for rq in reserve_quota:
        try:
            cur.execute('INSERT OR IGNORE INTO reserve_quota (device_code, device_name, current_stock, min_stock, max_stock, category) VALUES (?,?,?,?,?,?)', rq)
        except:
            pass
    
    # ========== 采购供应管理 - 评价参数定义 ==========
    eval_params = [
        ('P001', '产品质量', 30, '产品合格率'),
        ('P002', '交货准时', 25, '按时交货率'),
        ('P003', '服务态度', 20, '售后服务质量'),
        ('P004', '价格竞争力', 15, '价格合理性'),
        ('P005', '技术支持', 10, '技术支持能力'),
    ]
    
    for ep in eval_params:
        try:
            cur.execute('INSERT OR IGNORE INTO evaluation_params (param_code, param_name, weight, description) VALUES (?,?,?,?)', ep)
        except:
            pass
    
    # ========== 采购供应管理 - 采购计划表 ==========
    purchase_plans = [
        ('PP001', '2026-Q3', '设备采购', 500000, '2026-07-01', '2026-09-30', '执行中'),
        ('PP002', '2026-Q3', '原材料采购', 300000, '2026-07-01', '2026-09-30', '执行中'),
        ('PP003', '2026-Q4', '设备采购', 600000, '2026-10-01', '2026-12-31', '待审批'),
    ]
    
    for pp in purchase_plans:
        try:
            cur.execute('INSERT OR IGNORE INTO purchase_plans (plan_code, plan_period, plan_type, plan_amount, start_date, end_date, status) VALUES (?,?,?,?,?,?,?)', pp)
        except:
            pass
    
    # ========== 采购供应管理 - 产品订货合同 ==========
    purchase_contracts = [
        ('CT001', 'SUP001', '西门子中国', '2026-06-01', 300000, 'CNC加工中心x2', '已生效', '2026-07-31', '张三'),
        ('CT002', 'SUP002', '宁波海天', '2026-05-15', 170000, '注塑机x2', '已生效', '2026-06-30', '赵六'),
        ('CT003', 'SUP005', '上海ABB', '2026-06-20', 180000, '焊接机器人x1', '待签署', '2026-08-31', '周八'),
    ]
    
    for pc in purchase_contracts:
        try:
            cur.execute('INSERT OR IGNORE INTO purchase_contracts (contract_code, supplier_code, supplier_name, sign_date, amount, content, status, delivery_date, handler) VALUES (?,?,?,?,?,?,?,?,?)', pc)
        except:
            pass
    
    # ========== 采购供应管理 - 供货计划通知单 ==========
    delivery_notices = [
        ('DN001', 'CT001', 'SUP001', '西门子中国', 'CNC加工中心x2', '2026-07-15', '待确认', '张三'),
        ('DN002', 'CT002', 'SUP002', '宁波海天', '注塑机x2', '2026-06-25', '已确认', '赵六'),
    ]
    
    for dn in delivery_notices:
        try:
            cur.execute('INSERT OR IGNORE INTO delivery_notices (notice_code, contract_code, supplier_code, supplier_name, delivery_content, delivery_date, status, handler) VALUES (?,?,?,?,?,?,?,?)', dn)
        except:
            pass
    
    # ========== 采购供应管理 - 计划跟踪表 ==========
    plan_tracking = [
        ('PP001', '设备采购', '2026-Q3', 500000, 300000, 60, '执行顺利'),
        ('PP002', '原材料采购', '2026-Q3', 300000, 250000, 83, '执行顺利'),
        ('PP003', '设备采购', '2026-Q4', 600000, 0, 0, '未开始'),
    ]
    
    for pt in plan_tracking:
        try:
            cur.execute('INSERT OR IGNORE INTO plan_tracking (plan_code, plan_name, plan_period, total_amount, completed_amount, completion_rate, remark) VALUES (?,?,?,?,?,?,?)', pt)
        except:
            pass
    
    # ========== 采购供应管理 - 请检单 ==========
    inspection_orders = [
        ('IO001', 'DEV001', 'CNC加工中心', '2026-06-15', '新设备到货检验', '合格', '王五'),
        ('IO002', 'DEV004', '数控机床', '2026-06-10', '新设备到货检验', '合格', '王五'),
        ('IO003', 'DEV003', '激光切割机', '2026-06-05', '维修后检验', '待检', '吴九'),
    ]
    
    for io in inspection_orders:
        try:
            cur.execute('INSERT INTO inspection_orders (order_code, device_code, device_name, inspection_date, reason, result, inspector) VALUES (?,?,?,?,?,?,?)', io)
        except:
            pass
    
    # ========== 采购供应管理 - 部门费用明细 ==========
    expense_details = [
        ('2026-06', '技术部', '设备维护', 5000, 'CNC加工中心保养'),
        ('2026-06', '财务部', '办公费用', 2000, '办公用品采购'),
        ('2026-06', '采购部', '差旅费用', 3500, '供应商考察'),
        ('2026-06', '生产部', '原材料', 25000, '本月原材料采购'),
    ]
    
    for ed in expense_details:
        try:
            cur.execute('INSERT INTO expense_details (month, department, expense_type, amount, remark) VALUES (?,?,?,?,?)', ed)
        except:
            pass
    
    # ========== 采购供应管理 - 质量整改确认 ==========
    quality_corrections = [
        ('QC001', 'SUP002', '宁波海天', '产品表面瑕疵', '2026-06-10', '已整改', '吴九', '已完成整改'),
        ('QC002', 'SUP004', '极光创新', '交货延迟', '2026-06-05', '已整改', '吴九', '已完成整改'),
    ]
    
    for qc in quality_corrections:
        try:
            cur.execute('INSERT INTO quality_corrections (correction_code, supplier_code, supplier_name, problem_desc, correction_date, status, handler, remark) VALUES (?,?,?,?,?,?,?,?)', qc)
        except:
            pass
    
    # ========== 采购供应管理 - 不合格品处理 ==========
    nonconforming_items = [
        ('NCI001', 'DEV002', '注塑机零件', '尺寸偏差', '2026-06-12', '退货', '赵六', '已退回供应商'),
        ('NCI002', '原材料', '铝合金板材', '厚度不符', '2026-06-08', '让步接收', '周八', '经检验可使用'),
    ]
    
    for nci in nonconforming_items:
        try:
            cur.execute('INSERT INTO nonconforming_items (item_code, product_code, product_name, problem_desc, found_date, handle_type, handler, remark) VALUES (?,?,?,?,?,?,?,?)', nci)
        except:
            pass
    
    # ========== 采购供应管理 - 采购成本分析 ==========
    cost_analysis = [
        ('2026-06', '设备采购', 350000, 330000, 20000, '成本节约'),
        ('2026-06', '原材料采购', 250000, 260000, -10000, '价格上涨'),
        ('2026-05', '设备采购', 280000, 275000, 5000, '成本节约'),
    ]
    
    for ca in cost_analysis:
        try:
            cur.execute('INSERT INTO cost_analysis (month, category, actual_cost, budget_cost, variance, analysis) VALUES (?,?,?,?,?,?)', ca)
        except:
            pass
    
    # ========== 采购供应管理 - 质量业绩分析 ==========
    quality_analysis = [
        ('2026-06', 'SUP001', '西门子', 98, 'A', '优秀'),
        ('2026-06', 'SUP002', '海天', 92, 'B', '良好'),
        ('2026-06', 'SUP003', '沈阳机床', 95, 'A', '优秀'),
        ('2026-06', 'SUP004', '极光创新', 88, 'B', '良好'),
        ('2026-06', 'SUP005', 'ABB', 99, 'A', '优秀'),
    ]
    
    for qa in quality_analysis:
        try:
            cur.execute('INSERT INTO quality_analysis (month, supplier_code, supplier_name, score, grade, evaluation) VALUES (?,?,?,?,?,?)', qa)
        except:
            pass
    
    # ========== 采购供应管理 - 车间生产计划 ==========
    production_plans = [
        ('PP001', 'A车间', '精密零件加工', '2026-06-20', '2026-06-25', 500, 420, 84),
        ('PP002', 'B车间', '塑料件注塑', '2026-06-18', '2026-06-24', 800, 750, 94),
        ('PP003', 'A车间', '金属件加工', '2026-06-22', '2026-06-28', 300, 0, 0),
    ]
    
    for pp in production_plans:
        try:
            cur.execute('INSERT INTO production_plans (plan_code, workshop, product_name, start_date, end_date, plan_quantity, completed_quantity, completion_rate) VALUES (?,?,?,?,?,?,?,?)', pp)
        except:
            pass
    
    conn.commit()
    conn.close()
    print('✅ 所有模块示例数据填充完成！')

if __name__ == '__main__':
    insert_all_sample_data()