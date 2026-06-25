import sqlite3
import random
from datetime import datetime, timedelta

def get_conn():
    return sqlite3.connect('management.db')

def add_recruitment_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加职位数据
    positions = [
        {'position_name': '高级软件工程师', 'department': '技术部', 'requirements': '5年以上开发经验，精通Java/Python', 'responsibilities': '负责核心系统开发', 'education': '本科', 'experience': '5-10年', 'salary_range': '15k-25k', 'position_type': '全职', 'status': '招聘中', 'closing_date': '2025-12-31'},
        {'position_name': '产品经理', 'department': '产品部', 'requirements': '3年以上产品经验', 'responsibilities': '产品规划与设计', 'education': '本科', 'experience': '3-5年', 'salary_range': '12k-20k', 'position_type': '全职', 'status': '招聘中', 'closing_date': '2025-12-31'},
        {'position_name': 'UI设计师', 'department': '设计部', 'requirements': '精通Figma/Sketch', 'responsibilities': '界面设计', 'education': '本科', 'experience': '2-5年', 'salary_range': '10k-18k', 'position_type': '全职', 'status': '招聘中', 'closing_date': '2025-12-31'},
        {'position_name': '测试工程师', 'department': '技术部', 'requirements': '2年以上测试经验', 'responsibilities': '软件测试', 'education': '专科', 'experience': '2-5年', 'salary_range': '8k-15k', 'position_type': '全职', 'status': '招聘中', 'closing_date': '2025-12-31'},
        {'position_name': '人力资源专员', 'department': '人事部', 'requirements': '熟悉HR流程', 'responsibilities': '招聘与员工管理', 'education': '本科', 'experience': '2-3年', 'salary_range': '7k-12k', 'position_type': '全职', 'status': '招聘中', 'closing_date': '2025-12-31'},
    ]
    
    for p in positions:
        cur.execute('''INSERT OR IGNORE INTO job_positions 
            (position_name, department, requirements, responsibilities, education, experience, salary_range, position_type, status, closing_date)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (p['position_name'], p['department'], p['requirements'], p['responsibilities'], p['education'], p['experience'], p['salary_range'], p['position_type'], p['status'], p['closing_date']))
    
    # 添加简历数据
    resumes = [
        {'candidate_name': '张三', 'phone': '13800138001', 'email': 'zhangsan@test.com', 'gender': '男', 'age': 28, 'education': '本科', 'experience': '5年', 'position_applied': '高级软件工程师', 'status': '待面试', 'source': 'BOSS直聘'},
        {'candidate_name': '李四', 'phone': '13800138002', 'email': 'lisi@test.com', 'gender': '女', 'age': 26, 'education': '本科', 'experience': '3年', 'position_applied': '产品经理', 'status': '待面试', 'source': '智联招聘'},
        {'candidate_name': '王五', 'phone': '13800138003', 'email': 'wangwu@test.com', 'gender': '男', 'age': 30, 'education': '硕士', 'experience': '6年', 'position_applied': '高级软件工程师', 'status': '待筛选', 'source': '拉勾网'},
        {'candidate_name': '赵六', 'phone': '13800138004', 'email': 'zhaoliu@test.com', 'gender': '女', 'age': 24, 'education': '本科', 'experience': '2年', 'position_applied': 'UI设计师', 'status': '已通过', 'source': '内部推荐'},
        {'candidate_name': '钱七', 'phone': '13800138005', 'email': 'qianqi@test.com', 'gender': '男', 'age': 25, 'education': '专科', 'experience': '3年', 'position_applied': '测试工程师', 'status': '待面试', 'source': '前程无忧'},
    ]
    
    for r in resumes:
        cur.execute('''INSERT OR IGNORE INTO resumes 
            (candidate_name, phone, email, gender, age, education, experience, position_applied, status, source)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (r['candidate_name'], r['phone'], r['email'], r['gender'], r['age'], r['education'], r['experience'], r['position_applied'], r['status'], r['source']))
    
    # 添加面试数据
    interviews = [
        {'resume_id': 1, 'candidate_name': '张三', 'position_name': '高级软件工程师', 'interview_date': '2025-02-15', 'interview_time': '10:00', 'interviewer': '李经理', 'location': '会议室A', 'round': '初试', 'result': '通过', 'score': 85, 'feedback': '技术扎实，沟通良好'},
        {'resume_id': 2, 'candidate_name': '李四', 'position_name': '产品经理', 'interview_date': '2025-02-16', 'interview_time': '14:00', 'interviewer': '王总监', 'location': '会议室B', 'round': '初试', 'result': '待面试', 'score': None, 'feedback': ''},
        {'resume_id': 4, 'candidate_name': '赵六', 'position_name': 'UI设计师', 'interview_date': '2025-02-10', 'interview_time': '09:00', 'interviewer': '陈主管', 'location': '会议室C', 'round': '复试', 'result': '通过', 'score': 90, 'feedback': '设计能力优秀'},
    ]
    
    for i in interviews:
        cur.execute('''INSERT OR IGNORE INTO interviews 
            (resume_id, candidate_name, position_name, interview_date, interview_time, interviewer, location, round, result, score, feedback)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)''', 
            (i['resume_id'], i['candidate_name'], i['position_name'], i['interview_date'], i['interview_time'], i['interviewer'], i['location'], i['round'], i['result'], i['score'], i['feedback']))
    
    conn.commit()
    conn.close()
    print("✓ 招聘管理数据添加完成")

def add_training_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加课程数据
    courses = [
        {'course_name': 'Python高级开发', 'course_code': 'PY-001', 'description': '深入学习Python高级特性', 'category': '技术培训', 'duration': 24, 'level': '高级', 'trainer': '张老师', 'max_participants': 20, 'status': '进行中', 'start_date': '2025-02-01', 'end_date': '2025-02-28', 'location': '培训室A'},
        {'course_name': '产品设计方法论', 'course_code': 'PRD-001', 'description': '学习产品设计流程与方法', 'category': '管理培训', 'duration': 16, 'level': '中级', 'trainer': '李老师', 'max_participants': 30, 'status': '未开始', 'start_date': '2025-03-01', 'end_date': '2025-03-15', 'location': '培训室B'},
        {'course_name': 'UI设计进阶', 'course_code': 'UI-001', 'description': '高级UI设计技巧', 'category': '职业发展', 'duration': 20, 'level': '中级', 'trainer': '王老师', 'max_participants': 15, 'status': '已结束', 'start_date': '2025-01-01', 'end_date': '2025-01-20', 'location': '培训室A'},
        {'course_name': '安全意识培训', 'course_code': 'SEC-001', 'description': '网络安全与数据保护', 'category': '安全培训', 'duration': 8, 'level': '初级', 'trainer': '陈老师', 'max_participants': 50, 'status': '进行中', 'start_date': '2025-02-10', 'end_date': '2025-02-15', 'location': '大会议室'},
        {'course_name': '项目管理基础', 'course_code': 'PM-001', 'description': 'PMP基础知识', 'category': '管理培训', 'duration': 32, 'level': '中级', 'trainer': '赵老师', 'max_participants': 25, 'status': '未开始', 'start_date': '2025-04-01', 'end_date': '2025-04-30', 'location': '培训室B'},
    ]
    
    for c in courses:
        cur.execute('''INSERT OR IGNORE INTO training_courses 
            (course_name, course_code, description, category, duration, level, trainer, max_participants, status, start_date, end_date, location)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', 
            (c['course_name'], c['course_code'], c['description'], c['category'], c['duration'], c['level'], c['trainer'], c['max_participants'], c['status'], c['start_date'], c['end_date'], c['location']))
    
    # 添加培训记录
    records = [
        {'course_id': 1, 'course_name': 'Python高级开发', 'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 92, 'certificate_no': 'CERT-PY-001'},
        {'course_id': 1, 'course_name': 'Python高级开发', 'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 88, 'certificate_no': 'CERT-PY-002'},
        {'course_id': 3, 'course_name': 'UI设计进阶', 'employee_no': 'EMP005', 'employee_name': '王五', 'department': '设计部', 'attendance': '出勤', 'completion_status': '已完成', 'score': 95, 'certificate_no': 'CERT-UI-001'},
        {'course_id': 4, 'course_name': '安全意识培训', 'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'attendance': '出勤', 'completion_status': '进行中', 'score': None, 'certificate_no': ''},
        {'course_id': 4, 'course_name': '安全意识培训', 'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'attendance': '未出勤', 'completion_status': '未完成', 'score': None, 'certificate_no': ''},
    ]
    
    for r in records:
        cur.execute('''INSERT OR IGNORE INTO training_records 
            (course_id, course_name, employee_no, employee_name, department, attendance, completion_status, score, certificate_no)
            VALUES (?,?,?,?,?,?,?,?,?)''', 
            (r['course_id'], r['course_name'], r['employee_no'], r['employee_name'], r['department'], r['attendance'], r['completion_status'], r['score'], r['certificate_no']))
    
    # 添加培训资料
    materials = [
        {'material_name': 'Python高级教程.pdf', 'course_id': 1, 'course_name': 'Python高级开发', 'file_type': '文档', 'uploaded_by': '张老师'},
        {'material_name': '产品设计案例.pptx', 'course_id': 2, 'course_name': '产品设计方法论', 'file_type': '文档', 'uploaded_by': '李老师'},
        {'material_name': 'UI设计素材.zip', 'course_id': 3, 'course_name': 'UI设计进阶', 'file_type': '其他', 'uploaded_by': '王老师'},
        {'material_name': '安全培训视频.mp4', 'course_id': 4, 'course_name': '安全意识培训', 'file_type': '视频', 'uploaded_by': '陈老师'},
        {'material_name': '项目管理模板.xlsx', 'course_id': 5, 'course_name': '项目管理基础', 'file_type': '文档', 'uploaded_by': '赵老师'},
    ]
    
    for m in materials:
        cur.execute('''INSERT OR IGNORE INTO training_materials 
            (material_name, course_id, course_name, file_type, uploaded_by)
            VALUES (?,?,?,?,?)''', 
            (m['material_name'], m['course_id'], m['course_name'], m['file_type'], m['uploaded_by']))
    
    conn.commit()
    conn.close()
    print("✓ 培训管理数据添加完成")

def add_performance_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加绩效考核
    appraisals = [
        {'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'appraisal_period': '2025-Q1', 'appraisal_date': '2025-01-15', 'evaluator': '李经理', 'objectives_score': 90, 'performance_score': 85, 'attitude_score': 95, 'teamwork_score': 88, 'total_score': 89.5, 'grade': 'B', 'comments': '工作表现优秀，团队协作良好', 'status': '已通过'},
        {'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'appraisal_period': '2025-Q1', 'appraisal_date': '2025-01-15', 'evaluator': '李经理', 'objectives_score': 85, 'performance_score': 92, 'attitude_score': 88, 'teamwork_score': 90, 'total_score': 88.75, 'grade': 'B', 'comments': '技术能力强，工作积极', 'status': '已通过'},
        {'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'appraisal_period': '2025-Q1', 'appraisal_date': '2025-01-15', 'evaluator': '王总监', 'objectives_score': 92, 'performance_score': 88, 'attitude_score': 90, 'teamwork_score': 95, 'total_score': 91.25, 'grade': 'A', 'comments': '产品思维清晰，沟通能力强', 'status': '已通过'},
        {'employee_no': 'EMP004', 'employee_name': '钱七', 'department': '人事部', 'appraisal_period': '2025-Q1', 'appraisal_date': '2025-01-15', 'evaluator': '张总监', 'objectives_score': 80, 'performance_score': 85, 'attitude_score': 92, 'teamwork_score': 88, 'total_score': 86.25, 'grade': 'B', 'comments': '人事工作细致', 'status': '待审核'},
        {'employee_no': 'EMP005', 'employee_name': '王五', 'department': '设计部', 'appraisal_period': '2025-Q1', 'appraisal_date': '2025-01-15', 'evaluator': '陈主管', 'objectives_score': 95, 'performance_score': 90, 'attitude_score': 85, 'teamwork_score': 88, 'total_score': 89.5, 'grade': 'B', 'comments': '设计水平高', 'status': '已通过'},
    ]
    
    for a in appraisals:
        cur.execute('''INSERT OR IGNORE INTO performance_appraisals 
            (employee_no, employee_name, department, appraisal_period, appraisal_date, evaluator, objectives_score, performance_score, attitude_score, teamwork_score, total_score, grade, comments, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', 
            (a['employee_no'], a['employee_name'], a['department'], a['appraisal_period'], a['appraisal_date'], a['evaluator'], a['objectives_score'], a['performance_score'], a['attitude_score'], a['teamwork_score'], a['total_score'], a['grade'], a['comments'], a['status']))
    
    # 添加考核指标
    indicators = [
        {'indicator_name': '项目完成率', 'category': '业绩指标', 'weight': 30, 'description': '按时完成项目的比例', 'status': '启用'},
        {'indicator_name': '代码质量', 'category': '业绩指标', 'weight': 20, 'description': '代码审查通过率', 'status': '启用'},
        {'indicator_name': '创新能力', 'category': '能力指标', 'weight': 15, 'description': '提出创新方案的能力', 'status': '启用'},
        {'indicator_name': '学习能力', 'category': '能力指标', 'weight': 10, 'description': '学习新技术的能力', 'status': '启用'},
        {'indicator_name': '工作态度', 'category': '态度指标', 'weight': 15, 'description': '工作积极性和责任心', 'status': '启用'},
        {'indicator_name': '团队协作', 'category': '团队指标', 'weight': 10, 'description': '团队合作精神', 'status': '启用'},
    ]
    
    for i in indicators:
        cur.execute('''INSERT OR IGNORE INTO performance_indicators 
            (indicator_name, category, weight, description, status)
            VALUES (?,?,?,?,?)''', 
            (i['indicator_name'], i['category'], i['weight'], i['description'], i['status']))
    
    # 添加绩效目标
    objectives = [
        {'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'objective_title': '完成核心系统开发', 'objective_description': 'Q1完成核心模块开发', 'target': 100, 'actual': 95, 'completion_rate': 95, 'period': '2025-Q1', 'status': '已完成'},
        {'employee_no': 'EMP001', 'employee_name': '张三', 'department': '技术部', 'objective_title': '代码审查通过率', 'objective_description': '保持代码审查通过率95%以上', 'target': 95, 'actual': 98, 'completion_rate': 103.16, 'period': '2025-Q1', 'status': '已完成'},
        {'employee_no': 'EMP003', 'employee_name': '赵六', 'department': '产品部', 'objective_title': '产品需求文档', 'objective_description': '完成3个产品需求文档', 'target': 3, 'actual': 3, 'completion_rate': 100, 'period': '2025-Q1', 'status': '已完成'},
        {'employee_no': 'EMP002', 'employee_name': '李四', 'department': '技术部', 'objective_title': '系统优化', 'objective_description': '完成系统性能优化', 'target': 1, 'actual': 0.8, 'completion_rate': 80, 'period': '2025-Q1', 'status': '进行中'},
        {'employee_no': 'EMP005', 'employee_name': '王五', 'department': '设计部', 'objective_title': 'UI设计交付', 'objective_description': '交付5个页面设计', 'target': 5, 'actual': 5, 'completion_rate': 100, 'period': '2025-Q1', 'status': '已完成'},
    ]
    
    for o in objectives:
        cur.execute('''INSERT OR IGNORE INTO performance_objectives 
            (employee_no, employee_name, department, objective_title, objective_description, target, actual, completion_rate, period, status)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', 
            (o['employee_no'], o['employee_name'], o['department'], o['objective_title'], o['objective_description'], o['target'], o['actual'], o['completion_rate'], o['period'], o['status']))
    
    conn.commit()
    conn.close()
    print("✓ 绩效管理数据添加完成")

def add_asset_data():
    conn = get_conn()
    cur = conn.cursor()
    
    # 添加固定资产
    assets = [
        {'asset_code': 'PC-001', 'asset_name': '办公电脑', 'asset_type': 'IT设备', 'brand': '戴尔', 'model': 'OptiPlex 7090', 'purchase_date': '2024-01-15', 'purchase_price': 6500, 'useful_life': 5, 'residual_value': 500, 'location': '技术部办公室', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'PC-002', 'asset_name': '办公电脑', 'asset_type': 'IT设备', 'brand': '惠普', 'model': 'EliteDesk 800', 'purchase_date': '2024-02-20', 'purchase_price': 7200, 'useful_life': 5, 'residual_value': 500, 'location': '技术部办公室', 'responsible_person': '李四', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'LAP-001', 'asset_name': '笔记本电脑', 'asset_type': 'IT设备', 'brand': '联想', 'model': 'ThinkPad X1', 'purchase_date': '2024-03-10', 'purchase_price': 12000, 'useful_life': 5, 'residual_value': 1000, 'location': '产品部办公室', 'responsible_person': '赵六', 'status': '在用', 'department': '产品部'},
        {'asset_code': 'MON-001', 'asset_name': '显示器', 'asset_type': '办公设备', 'brand': '三星', 'model': '27寸4K', 'purchase_date': '2024-01-15', 'purchase_price': 2500, 'useful_life': 5, 'residual_value': 200, 'location': '技术部办公室', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
        {'asset_code': 'PRT-001', 'asset_name': '打印机', 'asset_type': '办公设备', 'brand': '惠普', 'model': 'LaserJet Pro', 'purchase_date': '2023-06-01', 'purchase_price': 4500, 'useful_life': 5, 'residual_value': 300, 'location': '打印室', 'responsible_person': '钱七', 'status': '在用', 'department': '人事部'},
        {'asset_code': 'CAM-001', 'asset_name': '监控摄像头', 'asset_type': '其他', 'brand': '海康威视', 'model': 'DS-2CD3T', 'purchase_date': '2024-01-01', 'purchase_price': 800, 'useful_life': 5, 'residual_value': 50, 'location': '办公区', 'responsible_person': '钱七', 'status': '在用', 'department': '人事部'},
        {'asset_code': 'PRO-001', 'asset_name': '投影仪', 'asset_type': '办公设备', 'brand': '爱普生', 'model': 'CB-FH52', 'purchase_date': '2024-04-15', 'purchase_price': 5500, 'useful_life': 5, 'residual_value': 500, 'location': '会议室A', 'responsible_person': '钱七', 'status': '在用', 'department': '人事部'},
        {'asset_code': 'FUR-001', 'asset_name': '办公桌椅', 'asset_type': '办公设备', 'brand': '震旦', 'model': '标准款', 'purchase_date': '2024-01-01', 'purchase_price': 1200, 'useful_life': 8, 'residual_value': 100, 'location': '技术部办公室', 'responsible_person': '张三', 'status': '在用', 'department': '技术部'},
    ]
    
    for a in assets:
        current_value = a['purchase_price'] - ((a['purchase_price'] - a['residual_value']) / (a['useful_life'] * 12))
        cur.execute('''INSERT OR IGNORE INTO fixed_assets 
            (asset_code, asset_name, asset_type, brand, model, purchase_date, purchase_price, useful_life, residual_value, current_value, location, responsible_person, status, department)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', 
            (a['asset_code'], a['asset_name'], a['asset_type'], a['brand'], a['model'], a['purchase_date'], a['purchase_price'], a['useful_life'], a['residual_value'], current_value, a['location'], a['responsible_person'], a['status'], a['department']))
    
    # 添加折旧记录
    depreciations = [
        {'asset_id': 1, 'asset_code': 'PC-001', 'asset_name': '办公电脑', 'depreciation_date': '2025-01-01', 'depreciation_amount': 100, 'accumulated_depreciation': 1300, 'book_value': 5200},
        {'asset_id': 2, 'asset_code': 'PC-002', 'asset_name': '办公电脑', 'depreciation_date': '2025-01-01', 'depreciation_amount': 111.67, 'accumulated_depreciation': 1116.7, 'book_value': 6083.3},
        {'asset_id': 3, 'asset_code': 'LAP-001', 'asset_name': '笔记本电脑', 'depreciation_date': '2025-01-01', 'depreciation_amount': 183.33, 'accumulated_depreciation': 1650, 'book_value': 10350},
        {'asset_id': 4, 'asset_code': 'MON-001', 'asset_name': '显示器', 'depreciation_date': '2025-01-01', 'depreciation_amount': 38.33, 'accumulated_depreciation': 460, 'book_value': 2040},
        {'asset_id': 5, 'asset_code': 'PRT-001', 'asset_name': '打印机', 'depreciation_date': '2025-01-01', 'depreciation_amount': 66.67, 'accumulated_depreciation': 533.36, 'book_value': 3966.64},
    ]
    
    for d in depreciations:
        cur.execute('''INSERT OR IGNORE INTO asset_depreciation 
            (asset_id, asset_code, asset_name, depreciation_date, depreciation_amount, accumulated_depreciation, book_value)
            VALUES (?,?,?,?,?,?,?)''', 
            (d['asset_id'], d['asset_code'], d['asset_name'], d['depreciation_date'], d['depreciation_amount'], d['accumulated_depreciation'], d['book_value']))
    
    # 添加维修记录
    maintenances = [
        {'asset_id': 1, 'asset_code': 'PC-001', 'asset_name': '办公电脑', 'maintenance_date': '2024-11-15', 'maintenance_type': '故障维修', 'maintenance_cost': 350, 'description': '更换硬盘', 'maintenance_company': '戴尔售后', 'status': '已完成'},
        {'asset_id': 5, 'asset_code': 'PRT-001', 'asset_name': '打印机', 'maintenance_date': '2024-12-20', 'maintenance_type': '日常保养', 'maintenance_cost': 150, 'description': '清洁保养', 'maintenance_company': '惠普售后', 'status': '已完成'},
        {'asset_id': 3, 'asset_code': 'LAP-001', 'asset_name': '笔记本电脑', 'maintenance_date': '2025-01-10', 'maintenance_type': '故障维修', 'maintenance_cost': 800, 'description': '更换屏幕', 'maintenance_company': '联想售后', 'status': '已完成'},
        {'asset_id': 7, 'asset_code': 'PRO-001', 'asset_name': '投影仪', 'maintenance_date': '2025-02-01', 'maintenance_type': '日常保养', 'maintenance_cost': 200, 'description': '灯泡检查', 'maintenance_company': '爱普生售后', 'status': '进行中'},
    ]
    
    for m in maintenances:
        cur.execute('''INSERT OR IGNORE INTO asset_maintenance 
            (asset_id, asset_code, asset_name, maintenance_date, maintenance_type, maintenance_cost, description, maintenance_company, status)
            VALUES (?,?,?,?,?,?,?,?,?)''', 
            (m['asset_id'], m['asset_code'], m['asset_name'], m['maintenance_date'], m['maintenance_type'], m['maintenance_cost'], m['description'], m['maintenance_company'], m['status']))
    
    conn.commit()
    conn.close()
    print("✓ 固定资产管理数据添加完成")

if __name__ == '__main__':
    print("正在为新模块添加数据...\n")
    add_recruitment_data()
    add_training_data()
    add_performance_data()
    add_asset_data()
    print("\n所有新模块数据添加完成！")
