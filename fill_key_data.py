import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print('正在填充设备管理和采购供应管理数据...')

# 设备基本信息
cur.execute('DELETE FROM device_info')
device_info = [
    ('DEV001', 'CNC加工中心', '西门子', '型号X500', 150000, '德国西门子', '精密零件加工'),
    ('DEV002', '注塑机', '海天', '型号ZS-300', 85000, '海天机械', '塑料件注塑'),
    ('DEV003', '激光切割机', '通快', '型号LC-6000', 220000, '德国通快', '金属板材切割'),
    ('DEV004', '数控机床', '沈阳机床', '型号TK-45', 95000, '沈阳机床', '金属零件加工'),
    ('DEV005', '3D打印机', '极光创新', '型号FDM-500', 45000, '极光创新', '快速原型制作'),
]
for dev in device_info:
    cur.execute('INSERT INTO device_info (device_code, device_name, supplier, spec_model, unit_price, manufacturer, remark) VALUES (?,?,?,?,?,?,?)', dev)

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

# 质量业绩分析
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

conn.commit()
conn.close()
print('✅ 数据填充完成！')