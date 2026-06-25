import sqlite3
import datetime

def insert_sample_data():
    conn = sqlite3.connect('management.db')
    cur = conn.cursor()
    
    # 员工档案示例数据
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
        try:
            cur.execute('INSERT OR IGNORE INTO employees (employee_no, employee_name, gender, birth_date, phone, email, id_card, department, position, hire_date, status, education, address, emergency_contact, emergency_phone, remark) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', emp)
        except:
            pass
    
    # 考勤记录示例数据
    today = datetime.date.today()
    attendance_data = []
    for i in range(1, 9):
        for day_offset in range(7):
            date = (today - datetime.timedelta(days=day_offset)).strftime('%Y-%m-%d')
            status = '正常' if day_offset % 3 != 0 else ('迟到' if day_offset % 5 == 0 else '正常')
            attendance_data.append((
                f'EMP00{i}',
                ['张三', '李四', '王五', '赵六', '孙七', '周八', '吴九', '郑十'][i-1],
                date,
                '08:30' if status == '正常' else '09:15',
                '17:30',
                status,
                0 if status == '正常' else 45,
                0,
                0 if day_offset % 4 != 0 else 2,
                ''
            ))
    
    for att in attendance_data:
        try:
            cur.execute('INSERT INTO attendance (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, late_minutes, early_minutes, overtime_hours, remark) VALUES (?,?,?,?,?,?,?,?,?,?)', att)
        except:
            pass
    
    # 请假申请示例数据
    leave_requests = [
        ('EMP001', '张三', '事假', '2026-06-25', '2026-06-26', 2, '家中有事需要处理', '已批准', '王五', '2026-06-20', '批准'),
        ('EMP003', '王五', '年假', '2026-07-01', '2026-07-05', 5, '年度休假', '待审批', '', '', ''),
        ('EMP005', '孙七', '病假', '2026-06-22', '2026-06-22', 1, '感冒发烧', '已批准', '王五', '2026-06-21', '批准'),
        ('EMP007', '吴九', '事假', '2026-06-28', '2026-06-28', 1, '家庭聚会', '已拒绝', '王五', '2026-06-20', '工作繁忙，暂不批准'),
        ('EMP002', '李四', '调休', '2026-06-24', '2026-06-24', 1, '周末加班调休', '待审批', '', '', ''),
    ]
    
    for lr in leave_requests:
        try:
            cur.execute('INSERT INTO leave_requests (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status, approver, approve_date, approve_remark) VALUES (?,?,?,?,?,?,?,?,?,?,?)', lr)
        except:
            pass
    
    # 报销申请示例数据
    reimbursements = [
        ('EMP001', '张三', '交通费', 280.00, '2026-06-20', '出差交通费报销', '已批准', '李四', '2026-06-21', 280.00, '同意报销'),
        ('EMP004', '赵六', '餐饮费', 156.00, '2026-06-19', '客户招待费用', '待审批', '', '', 0, ''),
        ('EMP006', '周八', '办公用品', 320.50, '2026-06-18', '购买办公文具', '已批准', '李四', '2026-06-19', 320.50, '同意报销'),
        ('EMP008', '郑十', '通讯费', 100.00, '2026-06-15', '手机话费报销', '已拒绝', '李四', '2026-06-16', 0, '超出报销标准'),
        ('EMP002', '李四', '差旅费', 1580.00, '2026-06-10', '外地出差费用', '已批准', '王五', '2026-06-12', 1580.00, '同意报销'),
    ]
    
    for re in reimbursements:
        try:
            cur.execute('INSERT INTO reimbursements (employee_no, employee_name, reimbursement_type, amount, apply_date, description, status, approver, approve_date, approve_amount, approve_remark) VALUES (?,?,?,?,?,?,?,?,?,?,?)', re)
        except:
            pass
    
    conn.commit()
    conn.close()
    print('✅ 示例数据填充完成！')

if __name__ == '__main__':
    insert_sample_data()