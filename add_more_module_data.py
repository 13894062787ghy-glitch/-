import sqlite3
import random
from datetime import datetime, timedelta

def get_conn():
    return sqlite3.connect('management.db')

def add_more_recruitment_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加更多职位数据
    positions = [
        {'position_name': '财务主管', 'department': '财务部', 'requirements': '财务相关专业，5年经验', 'responsibilities': '财务管理', 'education': '本科', 'experience': '5-10年', 'salary_range': '15k-25k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '市场专员', 'department': '市场部', 'requirements': '市场营销专业', 'responsibilities': '市场推广', 'education': '本科', 'experience': '1-3年', 'salary_range': '6k-12k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '行政助理', 'department': '行政部', 'requirements': '行政相关经验', 'responsibilities': '行政事务', 'education': '专科', 'experience': '1-3年', 'salary_range': '5k-8k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '前端开发工程师', 'department': '技术部', 'requirements': '精通React/Vue', 'responsibilities': '前端开发', 'education': '本科', 'experience': '2-5年', 'salary_range': '12k-20k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '后端开发工程师', 'department': '技术部', 'requirements': '精通Java/Go', 'responsibilities': '后端开发', 'education': '本科', 'experience': '3-5年', 'salary_range': '13k-22k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '数据库管理员', 'department': '技术部', 'requirements': '精通MySQL/Oracle', 'responsibilities': '数据库维护', 'education': '本科', 'experience': '3-5年', 'salary_range': '12k-20k', 'position_type': '全职', 'status': '已关闭'},
        {'position_name': '商务经理', 'department': '商务部', 'requirements': '商务谈判经验', 'responsibilities': '商务拓展', 'education': '本科', 'experience': '5-10年', 'salary_range': '15k-25k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '客服专员', 'department': '客服部', 'requirements': '服务意识强', 'responsibilities': '客户服务', 'education': '高中', 'experience': '不限', 'salary_range': '4k-7k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '法务专员', 'department': '法务部', 'requirements': '法律专业', 'responsibilities': '法务咨询', 'education': '本科', 'experience': '2-5年', 'salary_range': '10k-18k', 'position_type': '全职', 'status': '招聘中'},
        {'position_name': '运营专员', 'department': '运营部', 'requirements': '运营经验', 'responsibilities': '运营管理', 'education': '本科', 'experience': '1-3年', 'salary_range': '7k-12k', 'position_type': '全职', 'status': '招聘中'},
    ]
    
    for p in positions:
        cur.execute('''INSERT INTO job_positions 
            (position_name, department, requirements, responsibilities, education, experience, salary_range, position_type, status)
            VALUES (?,?,?,?,?,?,?,?,?)''', 
            (p['position_name'], p['department'], p['requirements'], p['responsibilities'], p['education'], p['experience'], p['salary_range'], p['position_type'], p['status']))
    
    # 添加更多简历数据
    resumes = [
        {'candidate_name': '孙八', 'phone': '13800138008', 'email': 'sunba@test.com', 'gender': '男', 'age': 32, 'education': '硕士', 'experience': '8年', 'position_applied': '财务主管', 'status': '待面试', 'source': '智联招聘'},
        {'candidate_name': '周九', 'phone': '13800138009', 'email': 'zhoujiu@test.com', 'gender': '女', 'age': 27, 'education': '本科', 'experience': '4年', 'position_applied': '市场专员', 'status': '待筛选', 'source': '前程无忧'},
        {'candidate_name': '吴十', 'phone': '13800138010', 'email': 'wushi@test.com', 'gender': '男', 'age': 24, 'education': '本科', 'experience': '2年', 'position_applied': '前端开发工程师', 'status': '待面试', 'source': '拉勾网'},
        {'candidate_name': '郑十一', 'phone': '13800138011', 'email': 'zheng11@test.com', 'gender': '女', 'age': 29, 'education': '本科', 'experience': '5年', 'position_applied': '后端开发工程师', 'status': '已通过', 'source': 'BOSS直聘'},
        {'candidate_name': '王十二', 'phone': '13800138012', 'email': 'wang12@test.com', 'gender': '男', 'age': 26, 'education': '本科', 'experience': '3年', 'position_applied': '前端开发工程师', 'status': '待筛选', 'source': '内部推荐'},
        {'candidate_name': '冯十三', 'phone': '13800138013', 'email': 'feng13@test.com', 'gender': '女', 'age': 31, 'education': '硕士', 'experience': '6年', 'position_applied': '商务经理', 'status': '待面试', 'source': '智联招聘'},
        {'candidate_name': '陈十四', 'phone': '13800138014', 'email': 'chen14@test.com', 'gender': '男', 'age': 23, 'education': '专科', 'experience': '1年', 'position_applied': '客服专员', 'status': '已拒绝', 'source': '前程无忧'},
        {'candidate_name': '褚十五', 'phone': '13800138015', 'email': 'chu15@test.com', 'gender': '女', 'age': 28, 'education': '本科', 'experience': '4年', 'position_applied': '法务专员', 'status': '待筛选', 'source': '拉勾网'},
        {'candidate_name': '卫十六', 'phone': '13800138016', 'email': 'wei16@test.com', 'gender': '男', 'age': 25, 'education': '本科', 'experience': '2年', 'position_applied': '运营专员', 'status': '待面试', 'source': 'BOSS直聘'},
        {'candidate_name': '蒋十七', 'phone': '13800138017', 'email': 'jiang17@test.com', 'gender': '女', 'age': 27, 'education': '硕士', 'experience': '3年', 'position_applied': '市场专员', 'status': '已通过', 'source': '内部推荐'},
    ]
    
    for r in resumes:
        cur.execute('''INSERT INTO resumes 
            (candidate_name, phone, email, gender, age, education, experience, position_applied, status, source)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (r['candidate_name'], r['phone'], r['email'], r['gender'], r['age'], r['education'], r['experience'], r['position_applied'], r['status'], r['source']))
    
    # 添加更多面试数据
    interviews = [
        {'resume_id': 6, 'candidate_name': '孙八', 'position_name': '财务主管', 'interview_date': '2025-02-20', 'interview_time': '14:00', 'interviewer': '张总', 'location': '会议室A', 'round': '初试', 'result': '待面试', 'score': None, 'feedback': ''},
        {'resume_id': 8, 'candidate_name': '吴十', 'position_name': '前端开发工程师', 'interview_date': '2025-02-21', 'interview_time': '10:00', 'interviewer': '李经理', 'location': '会议室B', 'round': '初试', 'result': '待面试', 'score': None, 'feedback': ''},
        {'resume_id': 9, 'candidate_name': '郑十一', 'position_name': '后端开发工程师', 'interview_date': '2025-02-18', 'interview_time': '15:00', 'interviewer': '王总监', 'location': '会议室C', 'round': '复试', 'result': '通过', 'score': 88, 'feedback': '技术能力强'},
        {'resume_id': 11, 'candidate_name': '冯十三', 'position_name': '商务经理', 'interview_date': '2025-02-19', 'interview_time': '11:00', 'interviewer': '陈总', 'location': '会议室A', 'round': '初试', 'result': '待面试', 'score': None, 'feedback': ''},
        {'resume_id': 13, 'candidate_name': '卫十六', 'position_name': '运营专员', 'interview_date': '2025-02-22', 'interview_time': '09:00', 'interviewer': '刘主管', 'location': '会议室B', 'round': '初试', 'result': '待面试', 'score': None, 'feedback': ''},
    ]
    
    for i in interviews:
        cur.execute('''INSERT INTO interviews 
            (resume_id, candidate_name, position_name, interview_date, interview_time, interviewer, location, round, result, score, feedback)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)''', 
            (i['resume_id'], i['candidate_name'], i['position_name'], i['interview_date'], i['interview_time'], i['interviewer'], i['location'], i['round'], i['result'], i['score'], i['feedback']))
    
    conn.commit()
    conn.close()
    print("✓ 招聘管理数据添加完成")

def add_more_training_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加更多课程数据
    courses = [
        {'course_name': 'Excel高级应用', 'course_code': 'EX-001', 'description': 'Excel数据处理与分析', 'category': '技术培训', 'duration': 16, 'level': '中级', 'trainer': '周老师', 'max_participants': 30, 'status': '未开始'},
        {'course_name': '沟通技巧培训', 'course_code': 'COM-001', 'description': '职场沟通技巧', 'category': '职业发展', 'duration': 8, 'level': '初级', 'trainer': '吴老师', 'max_participants': 40, 'status': '未开始'},
        {'course_name': '时间管理', 'course_code': 'TM-001', 'description': '高效时间管理方法', 'category': '职业发展', 'duration': 8, 'level': '初级', 'trainer': '郑老师', 'max_participants': 35, 'status': '进行中'},
        {'course_name': '领导力培养', 'course_code': 'LE-001', 'description': '中层领导力提升', 'category': '管理培训', 'duration': 24, 'level': '高级', 'trainer': '王老师', 'max_participants': 20, 'status': '未开始'},
        {'course_name': '大数据技术入门', 'course_code': 'BD-001', 'description': 'Hadoop/Spark基础', 'category': '技术培训', 'duration': 32, 'level': '中级', 'trainer': '陈老师', 'max_participants': 15, 'status': '未开始'},
    ]
    
    for c in courses:
        cur.execute('''INSERT INTO training_courses 
            (course_name, course_code, description, category, duration, level, trainer, max_participants, status)
            VALUES (?,?,?,?,?,?,?,?,?)''', 
            (c['course_name'], c['course_code'], c['description'], c['category'], c['duration'], c['level'], c['trainer'], c['max_participants'], c['status']))
    
    # 添加更多培训记录
    records = [
        {'course_id': 6, 'course_name': 'Excel高级应用', 'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 95},
        {'course_id': 7, 'course_name': '沟通技巧培训', 'employee_no': 'EMP004', 'employee_name': '钱七', 'department': '人事部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 90},
        {'course_id': 8, 'course_name': '时间管理', 'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'attendance': '出勤', 'completion_status': '进行中', 'score': None},
        {'course_id': 9, 'course_name': '领导力培养', 'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'attendance': '未出勤', 'completion_status': '未完成', 'score': None},
        {'course_id': 6, 'course_name': 'Excel高级应用', 'employee_no': 'EMP004', 'employee_name': '钱七', 'department': '人事部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 92},
    ]
    
    for r in records:
        cur.execute('''INSERT INTO training_records 
            (course_id, course_name, employee_no, employee_name, department, attendance, completion_status, score)
            VALUES (?,?,?,?,?,?,?,?)''', 
            (r['course_id'], r['course_name'], r['employee_no'], r['employee_name'], r['department'], r['attendance'], r['completion_status'], r['score']))
    
    # 添加更多培训资料
    materials = [
        {'material_name': 'Python进阶指南.pdf', 'course_id': 1, 'course_name': 'Python高级开发', 'file_type': '文档', 'uploaded_by': '张老师'},
        {'material_name': '沟通技巧手册.docx', 'course_id': 7, 'course_name': '沟通技巧培训', 'file_type': '文档', 'uploaded_by': '吴老师'},
        {'material_name': '时间管理工具.xlsx', 'course_id': 8, 'course_name': '时间管理', 'file_type': '文档', 'uploaded_by': '郑老师'},
        {'material_name': '领导力模型.pdf', 'course_id': 9, 'course_name': '领导力培养', 'file_type': '文档', 'uploaded_by': '王老师'},
        {'material_name': '大数据技术图谱.png', 'course_id': 10, 'course_name': '大数据技术入门', 'file_type': '图片', 'uploaded_by': '陈老师'},
    ]
    
    for m in materials:
        cur.execute('''INSERT INTO training_materials 
            (material_name, course_id, course_name, file_type, uploaded_by)
            VALUES (?,?,?,?,?)''', 
            (m['material_name'], m['course_id'], m['course_name'], m['file_type'], m['uploaded_by']))
    
    conn.commit()
    conn.close()
    print("✓ 培训管理数据添加完成")

def add_more_performance_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加更多绩效考核
    appraisals = [
        {'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'appraisal_period': '2024-Q4', 'appraisal_date': '2024-10-15', 'evaluator': '李经理', 'objectives_score': 92, 'performance_score': 88, 'attitude_score': 95, 'teamwork_score': 90, 'total_score': 91.25, 'grade': 'A', 'comments': '表现优秀', 'status': '已通过'},
        {'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'appraisal_period': '2024-Q4', 'appraisal_date': '2024-10-15', 'evaluator': '李经理', 'objectives_score': 85, 'performance_score': 90, 'attitude_score': 88, 'teamwork_score': 92, 'total_score': 88.75, 'grade': 'B', 'comments': '工作认真', 'status': '已通过'},
        {'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'appraisal_period': '2024-Q4', 'appraisal_date': '2024-10-15', 'evaluator': '王总监', 'objectives_score': 90, 'performance_score': 92, 'attitude_score': 88, 'teamwork_score': 95, 'total_score': 91.25, 'grade': 'A', 'comments': '创新能力强', 'status': '已通过'},
        {'employee_no': 'EMP004', 'employee_name': '钱七', 'department': '人事部', 'appraisal_period': '2024-Q4', 'appraisal_date': '2024-10-15', 'evaluator': '张总监', 'objectives_score': 82, 'performance_score': 85, 'attitude_score': 90, 'teamwork_score': 88, 'total_score': 86.25, 'grade': 'B', 'comments': '服务意识强', 'status': '已通过'},
    ]
    
    for a in appraisals:
        cur.execute('''INSERT INTO performance_appraisals 
            (employee_no, employee_name, department, appraisal_period, appraisal_date, evaluator, objectives_score, performance_score, attitude_score, teamwork_score, total_score, grade, comments, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', 
            (a['employee_no'], a['employee_name'], a['department'], a['appraisal_period'], a['appraisal_date'], a['evaluator'], a['objectives_score'], a['performance_score'], a['attitude_score'], a['teamwork_score'], a['total_score'], a['grade'], a['comments'], a['status']))
    
    # 添加更多考核指标
    indicators = [
        {'indicator_name': '客户满意度', 'category': '业绩指标', 'weight': 20, 'description': '客户反馈评分', 'status': '启用'},
        {'indicator_name': '成本控制', 'category': '业绩指标', 'weight': 15, 'description': '成本节约比例', 'status': '启用'},
        {'indicator_name': '领导能力', 'category': '能力指标', 'weight': 15, 'description': '团队管理能力', 'status': '启用'},
    ]
    
    for i in indicators:
        cur.execute('''INSERT INTO performance_indicators 
            (indicator_name, category, weight, description, status)
            VALUES (?,?,?,?,?)''', 
            (i['indicator_name'], i['category'], i['weight'], i['description'], i['status']))
    
    # 添加更多绩效目标
    objectives = [
        {'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'objective_title': '系统优化项目', 'objective_description': '完成系统性能优化', 'target': 1, 'actual': 0.9, 'completion_rate': 90, 'period': '2025-Q1', 'status': '进行中'},
        {'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'objective_title': '代码质量提升', 'objective_description': '提升代码审查通过率', 'target': 98, 'actual': 95, 'completion_rate': 96.94, 'period': '2025-Q1', 'status': '进行中'},
        {'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'objective_title': '产品规划', 'objective_description': '完成产品路线图', 'target': 1, 'actual': 1, 'completion_rate': 100, 'period': '2025-Q1', 'status': '已完成'},
    ]
    
    for o in objectives:
        cur.execute('''INSERT INTO performance_objectives 
            (employee_no, employee_name, department, objective_title, objective_description, target, actual, completion_rate, period, status)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (o['employee_no'], o['employee_name'], o['department'], o['objective_title'], o['objective_description'], o['target'], o['actual'], o['completion_rate'], o['period'], o['status']))
    
    conn.commit()
    conn.close()
    print("✓ 绩效管理数据添加完成")

def add_more_asset_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加更多固定资产
    assets = [
        {'asset_code': 'CHA-001', 'asset_name': '办公椅', 'asset_type': '办公设备', 'brand': '震旦', 'model': '人体工学椅', 'purchase_date': '2024-02-01', 'purchase_price': 1500, 'useful_life': 5, 'residual_value': 100, 'location': '技术部办公室', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'DES-001', 'asset_name': '办公桌', 'asset_type': '办公设备', 'brand': '震旦', 'model': '标准款', 'purchase_date': '2024-01-01', 'purchase_price': 800, 'useful_life': 10, 'residual_value': 50, 'location': '技术部办公室', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'AC-001', 'asset_name': '空调', 'asset_type': '办公设备', 'brand': '格力', 'model': '3匹柜机', 'purchase_date': '2023-06-01', 'purchase_price': 6000, 'useful_life': 8, 'residual_value': 500, 'location': '会议室A', 'responsible_person': '钱七', 'status': '在用', 'department': '人事部'},
        {'asset_code': 'SER-001', 'asset_name': '服务器', 'asset_type': 'IT设备', 'brand': '戴尔', 'model': 'PowerEdge R740', 'purchase_date': '2024-01-01', 'purchase_price': 35000, 'useful_life': 5, 'residual_value': 3000, 'location': '机房', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'SW-001', 'asset_name': '交换机', 'asset_type': 'IT设备', 'brand': '华为', 'model': 'S5700', 'purchase_date': '2024-01-01', 'purchase_price': 5000, 'useful_life': 5, 'residual_value': 400, 'location': '机房', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
    ]
    
    for a in assets:
        current_value = a['purchase_price'] - ((a['purchase_price'] - a['residual_value']) / (a['useful_life'] * 12))
        cur.execute('''INSERT INTO fixed_assets 
            (asset_code, asset_name, asset_type, brand, model, purchase_date, purchase_price, useful_life, residual_value, current_value, location, responsible_person, status, department)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', 
            (a['asset_code'], a['asset_name'], a['asset_type'], a['brand'], a['model'], a['purchase_date'], a['purchase_price'], a['useful_life'], a['residual_value'], current_value, a['location'], a['responsible_person'], a['status'], a['department']))
    
    # 添加更多折旧记录
    depreciations = [
        {'asset_id': 9, 'asset_code': 'SER-001', 'asset_name': '服务器', 'depreciation_date': '2025-01-01', 'depreciation_amount': 533.33, 'accumulated_depreciation': 1600, 'book_value': 33400},
        {'asset_id': 10, 'asset_code': 'SW-001', 'asset_name': '交换机', 'depreciation_date': '2025-01-01', 'depreciation_amount': 76.67, 'accumulated_depreciation': 920, 'book_value': 4080},
    ]
    
    for d in depreciations:
        cur.execute('''INSERT INTO asset_depreciation 
            (asset_id, asset_code, asset_name, depreciation_date, depreciation_amount, accumulated_depreciation, book_value)
            VALUES (?,?,?,?,?,?,?)''', 
            (d['asset_id'], d['asset_code'], d['asset_name'], d['depreciation_date'], d['depreciation_amount'], d['accumulated_depreciation'], d['book_value']))
    
    # 添加更多维修记录
    maintenances = [
        {'asset_id': 9, 'asset_code': 'SER-001', 'asset_name': '服务器', 'maintenance_date': '2025-01-20', 'maintenance_type': '日常保养', 'maintenance_cost': 500, 'description': '系统升级', 'maintenance_company': '戴尔售后', 'status': '已完成'},
        {'asset_id': 10, 'asset_code': 'SW-001', 'asset_name': '交换机', 'maintenance_date': '2025-02-05', 'maintenance_type': '故障维修', 'maintenance_cost': 300, 'description': '更换模块', 'maintenance_company': '华为售后', 'status': '已完成'},
        {'asset_id': 11, 'asset_code': 'CHA-001', 'asset_name': '办公椅', 'maintenance_date': '2025-01-15', 'maintenance_type': '故障维修', 'maintenance_cost': 150, 'description': '更换气压杆', 'maintenance_company': '震旦售后', 'status': '已完成'},
    ]
    
    for m in maintenances:
        cur.execute('''INSERT INTO asset_maintenance 
            (asset_id, asset_code, asset_name, maintenance_date, maintenance_type, maintenance_cost, description, maintenance_company, status)
            VALUES (?,?,?,?,?,?,?,?,?)''', 
            (m['asset_id'], m['asset_code'], m['asset_name'], m['maintenance_date'], m['maintenance_type'], m['maintenance_cost'], m['description'], m['maintenance_company'], m['status']))
    
    conn.commit()
    conn.close()
    print("✓ 固定资产管理数据添加完成")

if __name__ == '__main__':
    print("正在为新模块添加更多数据...\n")
    add_more_recruitment_data()
    add_more_training_data()
    add_more_performance_data()
    add_more_asset_data()
    print("\n所有新模块数据添加完成！")
