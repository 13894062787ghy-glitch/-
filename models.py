"""
数据库模型 - 支持 SQLite 和 MySQL 两种数据库
通过环境变量 DB_TYPE 切换，默认使用 SQLite
"""
import os
from datetime import datetime

from db import get_conn, DB_TYPE, DB_PATH


def init_db():
    """初始化数据库，包含异常处理"""
    if DB_TYPE == 'mysql':
        return _init_db_mysql()
    try:
        conn = get_conn()
        cur = conn.cursor()

        # 用户表
        cur.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            personal_salary_no TEXT,
            user_type TEXT NOT NULL DEFAULT 'employee'
        )''')

        # 工资信息表
        cur.execute('''CREATE TABLE IF NOT EXISTS salary_info (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        personal_salary_no TEXT,
        department_no TEXT,
        department_name TEXT,
        employee_name TEXT NOT NULL,
        salary_year INTEGER,
        salary_month INTEGER,
        position_salary REAL DEFAULT 0,
        seniority_salary REAL DEFAULT 0,
        fixed_total REAL DEFAULT 0,
        performance_salary REAL DEFAULT 0,
        overtime_salary REAL DEFAULT 0,
        supplement_deduct REAL DEFAULT 0,
        one_child_subsidy REAL DEFAULT 0,
        housing_subsidy REAL DEFAULT 0,
        housing_fund REAL DEFAULT 0,
        endowment_insurance REAL DEFAULT 0,
        unemployment_insurance REAL DEFAULT 0,
        medical_insurance REAL DEFAULT 0,
        income_tax REAL DEFAULT 0,
        total_salary REAL DEFAULT 0,
        net_salary REAL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 设备基本信息
        cur.execute('''CREATE TABLE IF NOT EXISTS device_info (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_code TEXT,
        device_name TEXT NOT NULL,
        supplier TEXT,
        spec_model TEXT,
        unit_price REAL DEFAULT 0,
        manufacturer TEXT,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 设备库存
        cur.execute('''CREATE TABLE IF NOT EXISTS device_stock (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_code TEXT,
        device_name TEXT,
        stock_quantity INTEGER DEFAULT 0,
        device_status TEXT DEFAULT '正常',
        critical_value INTEGER DEFAULT 0,
        storage_location TEXT,
        remark TEXT,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 设备出入库
        cur.execute('''CREATE TABLE IF NOT EXISTS device_inout (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_code TEXT,
        device_name TEXT,
        operation_type TEXT,
        recipient TEXT,
        quantity INTEGER DEFAULT 0,
        source TEXT,
        destination TEXT,
        handler TEXT,
        operation_date TEXT DEFAULT CURRENT_TIMESTAMP,
        remark TEXT
    )''')

        # 设备采购
        cur.execute('''CREATE TABLE IF NOT EXISTS device_purchase (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_code TEXT,
        device_name TEXT,
        purchase_quantity INTEGER DEFAULT 0,
        purchase_date TEXT DEFAULT CURRENT_TIMESTAMP,
        remark TEXT
    )''')

    # 供应商
        cur.execute('''CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT NOT NULL,
        contact_person TEXT,
        person_in_charge TEXT,
        phone TEXT,
        zip_code TEXT,
        fax TEXT,
        address TEXT,
        supplier_type TEXT,
        quality_system TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS supplier_products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        drawing_no TEXT,
        model TEXT,
        spec TEXT,
        unit_price REAL DEFAULT 0,
        proportion REAL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS buyers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        buyer_name TEXT NOT NULL,
        phone TEXT,
        home_address TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS buyer_evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        evaluation_param TEXT,
        evaluation_value REAL DEFAULT 0,
        buyer_id INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS reserve_quota (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        material_name TEXT,
        standard_quota INTEGER DEFAULT 0,
        high_quota INTEGER DEFAULT 0,
        low_quota INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS quality_eval_params (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        param_range TEXT,
        result_level TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS purchase_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        drawing_no TEXT,
        material_name TEXT,
        unit TEXT,
        quantity REAL DEFAULT 0,
        supplier TEXT,
        plan_date TEXT DEFAULT CURRENT_TIMESTAMP,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS product_contracts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        contract_no TEXT,
        contract_terms TEXT,
        supplier TEXT,
        total_amount REAL DEFAULT 0,
        sign_date TEXT DEFAULT CURRENT_TIMESTAMP,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS supply_plan_notices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT,
        material_name TEXT,
        spec_model TEXT,
        unit TEXT,
        supply_quantity REAL DEFAULT 0,
        arrival_date TEXT,
        unit_price REAL DEFAULT 0,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS plan_tracking (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        drawing_no TEXT,
        material_name TEXT,
        unit TEXT,
        supplier_name TEXT,
        current_stock REAL DEFAULT 0,
        supply_quantity REAL DEFAULT 0,
        arrived_quantity REAL DEFAULT 0,
        purchase_status TEXT,
        quality_status TEXT,
        invoice_status TEXT,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS inspection_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        arrival_date TEXT,
        component_name TEXT,
        drawing_no TEXT,
        per_unit_quantity REAL DEFAULT 0,
        quantity REAL DEFAULT 0,
        inspection_result TEXT,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS department_expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_name TEXT,
        expense_amount REAL DEFAULT 0,
        occur_date TEXT DEFAULT CURRENT_TIMESTAMP,
        recorder TEXT,
        record_date TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS quality_rectification (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quality_no TEXT,
        reason_analysis TEXT,
        measures TEXT,
        execute_date TEXT,
        send_date TEXT,
        receive_date TEXT,
        receive_feedback TEXT,
        supplier_signature TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS unqualified_notices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_name TEXT,
        quality_no TEXT,
        department_opinion TEXT,
        return_date TEXT,
        handle_date TEXT,
        manager_signature TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS cost_analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier TEXT,
        product_name TEXT,
        total_amount REAL DEFAULT 0,
        quantity REAL DEFAULT 0,
        unit_price REAL DEFAULT 0,
        analysis_date TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS quality_performances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier TEXT,
        buyer TEXT,
        product_name TEXT,
        order_quantity REAL DEFAULT 0,
        arrival_quantity REAL DEFAULT 0,
        unqualified_quantity REAL DEFAULT 0,
        compliance_rate REAL DEFAULT 0,
        qualified_rate REAL DEFAULT 0,
        score REAL DEFAULT 0,
        level TEXT,
        analysis_date TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS workshop_plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        drawing_no TEXT,
        model TEXT,
        product_name TEXT,
        quantity REAL DEFAULT 0,
        unit TEXT,
        workshop_name TEXT,
        plan_date TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：员工档案管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT UNIQUE NOT NULL,
        employee_name TEXT NOT NULL,
        gender TEXT,
        birth_date TEXT,
        phone TEXT,
        email TEXT,
        id_card TEXT,
        department TEXT,
        position TEXT,
        hire_date TEXT,
        status TEXT DEFAULT '在职',
        education TEXT,
        address TEXT,
        emergency_contact TEXT,
        emergency_phone TEXT,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：考勤管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT NOT NULL,
        employee_name TEXT NOT NULL,
        attendance_date TEXT NOT NULL,
        check_in_time TEXT,
        check_out_time TEXT,
        status TEXT DEFAULT '正常',
        late_minutes INTEGER DEFAULT 0,
        early_minutes INTEGER DEFAULT 0,
        overtime_hours REAL DEFAULT 0,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：请假管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS leave_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT NOT NULL,
        employee_name TEXT NOT NULL,
        leave_type TEXT NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        days REAL NOT NULL,
        reason TEXT,
        status TEXT DEFAULT '待审批',
        approver TEXT,
        approve_date TEXT,
        approve_remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：报销管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS reimbursements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT NOT NULL,
        employee_name TEXT NOT NULL,
        reimbursement_type TEXT NOT NULL,
        amount REAL NOT NULL,
        apply_date TEXT NOT NULL,
        description TEXT,
        attachments TEXT,
        status TEXT DEFAULT '待审批',
        approver TEXT,
        approve_date TEXT,
        approve_amount REAL,
        approve_remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：招聘管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS job_positions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        position_name TEXT NOT NULL,
        department TEXT,
        requirements TEXT,
        responsibilities TEXT,
        education TEXT,
        experience TEXT,
        salary_range TEXT,
        position_type TEXT DEFAULT '全职',
        status TEXT DEFAULT '招聘中',
        publish_date TEXT DEFAULT CURRENT_TIMESTAMP,
        closing_date TEXT,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS resumes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        gender TEXT,
        age INTEGER,
        education TEXT,
        experience TEXT,
        position_applied TEXT,
        resume_file TEXT,
        apply_date TEXT DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT '待筛选',
        source TEXT,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS interviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        resume_id INTEGER,
        candidate_name TEXT,
        position_name TEXT,
        interview_date TEXT,
        interview_time TEXT,
        interviewer TEXT,
        location TEXT,
        round TEXT DEFAULT '初试',
        result TEXT DEFAULT '待面试',
        score INTEGER,
        feedback TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：培训管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS training_courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_name TEXT NOT NULL,
        course_code TEXT,
        description TEXT,
        category TEXT,
        duration INTEGER DEFAULT 0,
        level TEXT DEFAULT '初级',
        trainer TEXT,
        max_participants INTEGER DEFAULT 20,
        status TEXT DEFAULT '未开始',
        start_date TEXT,
        end_date TEXT,
        location TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS training_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        course_id INTEGER,
        course_name TEXT,
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        enrollment_date TEXT DEFAULT CURRENT_TIMESTAMP,
        attendance TEXT DEFAULT '未出勤',
        completion_status TEXT DEFAULT '未完成',
        score INTEGER,
        certificate_no TEXT,
        remark TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS training_materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        material_name TEXT NOT NULL,
        course_id INTEGER,
        course_name TEXT,
        file_path TEXT,
        file_type TEXT,
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP,
        uploaded_by TEXT,
        remark TEXT
    )''')

    # ================ 新增模块：绩效管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS performance_appraisals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        appraisal_period TEXT,
        appraisal_date TEXT DEFAULT CURRENT_TIMESTAMP,
        evaluator TEXT,
        objectives_score REAL DEFAULT 0,
        performance_score REAL DEFAULT 0,
        attitude_score REAL DEFAULT 0,
        teamwork_score REAL DEFAULT 0,
        total_score REAL DEFAULT 0,
        grade TEXT,
        comments TEXT,
        status TEXT DEFAULT '待审核',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS performance_indicators (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        indicator_name TEXT NOT NULL,
        category TEXT,
        weight REAL DEFAULT 0,
        description TEXT,
        status TEXT DEFAULT '启用',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS performance_objectives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        objective_title TEXT,
        objective_description TEXT,
        target REAL DEFAULT 0,
        actual REAL DEFAULT 0,
        completion_rate REAL DEFAULT 0,
        period TEXT,
        status TEXT DEFAULT '进行中',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ================ 新增模块：固定资产管理 ================
        cur.execute('''CREATE TABLE IF NOT EXISTS fixed_assets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_code TEXT UNIQUE NOT NULL,
        asset_name TEXT NOT NULL,
        asset_type TEXT,
        brand TEXT,
        model TEXT,
        purchase_date TEXT,
        purchase_price REAL DEFAULT 0,
        depreciation_method TEXT DEFAULT '直线法',
        useful_life INTEGER DEFAULT 5,
        residual_value REAL DEFAULT 0,
        current_value REAL DEFAULT 0,
        location TEXT,
        responsible_person TEXT,
        status TEXT DEFAULT '在用',
        department TEXT,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS asset_depreciation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id INTEGER,
        asset_code TEXT,
        asset_name TEXT,
        depreciation_date TEXT,
        depreciation_amount REAL DEFAULT 0,
        accumulated_depreciation REAL DEFAULT 0,
        book_value REAL DEFAULT 0,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS asset_maintenance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        asset_id INTEGER,
        asset_code TEXT,
        asset_name TEXT,
        maintenance_date TEXT,
        maintenance_type TEXT,
        maintenance_cost REAL DEFAULT 0,
        description TEXT,
        maintenance_company TEXT,
        status TEXT DEFAULT '已完成',
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 部门管理
        cur.execute('''CREATE TABLE IF NOT EXISTS departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dept_no TEXT UNIQUE,
        dept_name TEXT NOT NULL,
        parent_id INTEGER DEFAULT 0,
        dept_head TEXT,
        phone TEXT,
        description TEXT,
        sort_order INTEGER DEFAULT 0,
        status TEXT DEFAULT '在职',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 角色管理
        cur.execute('''CREATE TABLE IF NOT EXISTS roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_name TEXT NOT NULL,
        role_code TEXT UNIQUE,
        description TEXT,
        permissions TEXT,
        status TEXT DEFAULT '启用',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 审批流
        cur.execute('''CREATE TABLE IF NOT EXISTS approvals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        approval_no TEXT UNIQUE,
        approval_type TEXT NOT NULL,
        related_id INTEGER,
        applicant_no TEXT,
        applicant_name TEXT,
        department TEXT,
        title TEXT,
        content TEXT,
        status TEXT DEFAULT '待审批',
        current_approver TEXT,
        approval_history TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 工作日志
        cur.execute('''CREATE TABLE IF NOT EXISTS work_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        log_type TEXT DEFAULT '日报',
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        log_date TEXT,
        content TEXT,
        plan TEXT,
        problem TEXT,
        remark TEXT,
        status TEXT DEFAULT '已提交',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 会议管理
        cur.execute('''CREATE TABLE IF NOT EXISTS meetings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        meeting_no TEXT UNIQUE,
        title TEXT NOT NULL,
        room TEXT,
        meeting_date TEXT,
        start_time TEXT,
        end_time TEXT,
        organizer TEXT,
        participants TEXT,
        content TEXT,
        minutes TEXT,
        status TEXT DEFAULT '未开始',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 项目管理
        cur.execute('''CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_no TEXT UNIQUE,
        project_name TEXT NOT NULL,
        project_type TEXT,
        manager TEXT,
        members TEXT,
        start_date TEXT,
        end_date TEXT,
        progress INTEGER DEFAULT 0,
        budget REAL DEFAULT 0,
        cost REAL DEFAULT 0,
        description TEXT,
        status TEXT DEFAULT '进行中',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 项目任务
        cur.execute('''CREATE TABLE IF NOT EXISTS project_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id INTEGER,
        task_name TEXT NOT NULL,
        assignee TEXT,
        priority TEXT DEFAULT '中',
        start_date TEXT,
        due_date TEXT,
        progress INTEGER DEFAULT 0,
        description TEXT,
        status TEXT DEFAULT '待开始',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 消息通知
        cur.execute('''CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        receiver_no TEXT,
        receiver_name TEXT,
        type TEXT DEFAULT '系统',
        title TEXT NOT NULL,
        content TEXT,
        related_type TEXT,
        related_id INTEGER,
        is_read INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 文档中心
        cur.execute('''CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_no TEXT UNIQUE,
        title TEXT NOT NULL,
        category TEXT,
        author TEXT,
        file_path TEXT,
        file_size INTEGER DEFAULT 0,
        downloads INTEGER DEFAULT 0,
        description TEXT,
        permission TEXT DEFAULT '全员可见',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 意见反馈
        cur.execute('''CREATE TABLE IF NOT EXISTS feedbacks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        feedback_no TEXT UNIQUE,
        employee_no TEXT,
        employee_name TEXT,
        type TEXT,
        title TEXT NOT NULL,
        content TEXT,
        is_anonymous INTEGER DEFAULT 0,
        reply TEXT,
        status TEXT DEFAULT '待处理',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        reply_at TEXT
    )''')

        # 奖惩管理
        cur.execute('''CREATE TABLE IF NOT EXISTS rewards_punishments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rp_no TEXT UNIQUE,
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        type TEXT NOT NULL,
        category TEXT,
        amount REAL DEFAULT 0,
        reason TEXT,
        rp_date TEXT,
        approver TEXT,
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 调岗调薪
        cur.execute('''CREATE TABLE IF NOT EXISTS position_changes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        change_no TEXT UNIQUE,
        employee_no TEXT,
        employee_name TEXT,
        change_type TEXT NOT NULL,
        old_dept TEXT,
        old_position TEXT,
        old_salary REAL DEFAULT 0,
        new_dept TEXT,
        new_position TEXT,
        new_salary REAL DEFAULT 0,
        effective_date TEXT,
        reason TEXT,
        approver TEXT,
        status TEXT DEFAULT '已生效',
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 离职管理
        cur.execute('''CREATE TABLE IF NOT EXISTS resignations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        res_no TEXT UNIQUE,
        employee_no TEXT,
        employee_name TEXT,
        department TEXT,
        position TEXT,
        type TEXT,
        reason TEXT,
        apply_date TEXT,
        last_date TEXT,
        handover TEXT,
        handover_person TEXT,
        approver TEXT,
        status TEXT DEFAULT '待审批',
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 员工入职
        cur.execute('''CREATE TABLE IF NOT EXISTS onboarding (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        onboarding_no TEXT UNIQUE,
        candidate_name TEXT,
        phone TEXT,
        email TEXT,
        position TEXT,
        department TEXT,
        status TEXT DEFAULT '待入职',
        offer_sent INTEGER DEFAULT 0,
        documents TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 投票/问卷
        cur.execute('''CREATE TABLE IF NOT EXISTS surveys (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        survey_no TEXT UNIQUE,
        title TEXT NOT NULL,
        type TEXT DEFAULT '投票',
        description TEXT,
        options TEXT,
        end_date TEXT,
        is_anonymous INTEGER DEFAULT 1,
        status TEXT DEFAULT '进行中',
        creator TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 投票记录
        cur.execute('''CREATE TABLE IF NOT EXISTS survey_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        survey_id INTEGER,
        employee_no TEXT,
        answer TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 积分商城
        cur.execute('''CREATE TABLE IF NOT EXISTS points_mall (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        points INTEGER DEFAULT 0,
        stock INTEGER DEFAULT 0,
        image TEXT,
        description TEXT,
        status TEXT DEFAULT '上架',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 员工积分
        cur.execute('''CREATE TABLE IF NOT EXISTS employee_points (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT UNIQUE,
        total_points INTEGER DEFAULT 0,
        used_points INTEGER DEFAULT 0,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 积分兑换记录
        cur.execute('''CREATE TABLE IF NOT EXISTS point_exchanges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT,
        item_id INTEGER,
        item_name TEXT,
        points INTEGER,
        status TEXT DEFAULT '待领取',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 签到记录
        cur.execute('''CREATE TABLE IF NOT EXISTS checkins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_no TEXT,
        checkin_date TEXT,
        checkin_time TEXT,
        checkout_time TEXT,
        location TEXT,
        status TEXT DEFAULT '正常',
        remark TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ==================== 安全管理相关表 ====================
        # 操作日志
        cur.execute('''CREATE TABLE IF NOT EXISTS operation_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        action TEXT NOT NULL,
        module TEXT,
        detail TEXT,
        target_id INTEGER,
        target_type TEXT,
        status TEXT DEFAULT 'success',
        ip TEXT,
        user_agent TEXT,
        created_at TEXT NOT NULL
    )''')

        # 登录日志
        cur.execute('''CREATE TABLE IF NOT EXISTS login_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        status TEXT NOT NULL,
        ip TEXT,
        user_agent TEXT,
        reason TEXT,
        created_at TEXT NOT NULL
    )''')

    # 性能监控日志
        cur.execute('''CREATE TABLE IF NOT EXISTS performance_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        path TEXT NOT NULL,
        method TEXT,
        status_code INTEGER,
        duration_ms REAL,
        user_id INTEGER,
        created_at TEXT NOT NULL
    )''')

    # 错误日志
        cur.execute('''CREATE TABLE IF NOT EXISTS error_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        error_type TEXT,
        error_message TEXT,
        traceback TEXT,
        path TEXT,
        method TEXT,
        user_id INTEGER,
        created_at TEXT NOT NULL
    )''')

    # ==================== 业务增强表 ====================
        # 附件文件
        cur.execute('''CREATE TABLE IF NOT EXISTS attachments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        original_name TEXT,
        file_path TEXT NOT NULL,
        file_size INTEGER,
        mime_type TEXT,
        related_type TEXT,
        related_id INTEGER,
        uploaded_by INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # 通知公告
        cur.execute('''CREATE TABLE IF NOT EXISTS announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT,
        category TEXT DEFAULT '通知',
        priority TEXT DEFAULT '普通',
        target_type TEXT DEFAULT 'all',
        target_dept TEXT,
        is_pinned INTEGER DEFAULT 0,
        published_by INTEGER,
        published_at TEXT DEFAULT CURRENT_TIMESTAMP,
        expires_at TEXT,
        status TEXT DEFAULT 'published'
    )''')

    # 用户阅读记录
        cur.execute('''CREATE TABLE IF NOT EXISTS announcement_reads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        announcement_id INTEGER,
        user_id INTEGER,
        read_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # 站内消息
        cur.execute('''CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sender_id INTEGER,
        receiver_id INTEGER,
        title TEXT,
        content TEXT,
        msg_type TEXT DEFAULT 'system',
        is_read INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

        # 提醒事项（生日/周年）
        cur.execute('''CREATE TABLE IF NOT EXISTS reminders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reminder_type TEXT,
        target_id INTEGER,
        title TEXT,
        content TEXT,
        remind_date TEXT,
        status TEXT DEFAULT 'pending',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # 数据备份记录
        cur.execute('''CREATE TABLE IF NOT EXISTS backup_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        backup_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        file_size INTEGER,
        backup_type TEXT DEFAULT 'manual',
        status TEXT DEFAULT 'success',
        created_by INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )''')

    # ==================== 索引优化 ====================
    # 用户表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_users_type ON users(user_type)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_users_salary_no ON users(personal_salary_no)')

    # 工资表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_salary_no ON salary_info(personal_salary_no)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_salary_ym ON salary_info(salary_year, salary_month)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_salary_dept ON salary_info(department_no)')

    # 日志表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_oplog_user ON operation_logs(user_id)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_oplog_module ON operation_logs(module)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_oplog_created ON operation_logs(created_at)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_loginlog_user ON login_logs(username)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_loginlog_created ON login_logs(created_at)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_perflog_created ON performance_logs(created_at)')

        # 消息表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_msg_receiver ON messages(receiver_id, is_read)')

        # 公告表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_announce_published ON announcements(published_at)')

        # 附件表索引
        cur.execute('CREATE INDEX IF NOT EXISTS idx_attach_related ON attachments(related_type, related_id)')

    # ==================== 工作流引擎表 ====================
        # 工作流定义
        cur.execute('''CREATE TABLE IF NOT EXISTS workflow_definitions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT DEFAULT 'approval',
        status TEXT DEFAULT 'draft',
        config TEXT,
        created_by INTEGER,
        created_at TEXT NOT NULL,
        updated_at TEXT
    )''')

        # 工作流节点
        cur.execute('''CREATE TABLE IF NOT EXISTS workflow_nodes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        definition_id INTEGER NOT NULL,
        node_id TEXT NOT NULL,
        name TEXT,
        type TEXT,
        assignee INTEGER,
        position_x REAL,
        position_y REAL,
        config TEXT
    )''')

        # 工作流连线
        cur.execute('''CREATE TABLE IF NOT EXISTS workflow_lines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        definition_id INTEGER NOT NULL,
        line_id TEXT NOT NULL,
        source TEXT NOT NULL,
        target TEXT NOT NULL,
        label TEXT,
        condition TEXT
    )''')

        # 工作流实例
        cur.execute('''CREATE TABLE IF NOT EXISTS workflow_instances (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        definition_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        current_node TEXT,
        data TEXT,
        created_by INTEGER,
        created_at TEXT NOT NULL,
        updated_at TEXT
    )''')

        # 工作流审批记录
        cur.execute('''CREATE TABLE IF NOT EXISTS workflow_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        instance_id INTEGER NOT NULL,
        user_id INTEGER,
        action TEXT NOT NULL,
        comment TEXT,
        created_at TEXT NOT NULL
    )''')

    # ==================== 报表自定义表 ====================
        cur.execute('''CREATE TABLE IF NOT EXISTS report_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        report_type TEXT NOT NULL,
        columns TEXT,
        filters TEXT,
        is_default INTEGER DEFAULT 0,
        user_id INTEGER,
        created_at TEXT NOT NULL
    )''')

    # ==================== Webhook表 ====================
        cur.execute('''CREATE TABLE IF NOT EXISTS webhook_configs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        url TEXT NOT NULL,
        secret TEXT,
        events TEXT,
        updated_at TEXT
    )''')

        cur.execute('''CREATE TABLE IF NOT EXISTS webhook_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        config_id INTEGER,
        event TEXT,
        status TEXT,
        error TEXT,
        created_at TEXT NOT NULL
    )''')

        # 插入默认用户（仅当用户表为空时）
        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            import os
            from werkzeug.security import generate_password_hash
            # 从环境变量读取默认密码，默认使用随机密码
            default_password = os.environ.get('DEFAULT_PASSWORD', os.urandom(8).hex())
            pwd_hash = generate_password_hash(default_password)
            print(f"  生成的默认密码: {default_password}")
            print("  请在首次登录后及时修改密码！")
            cur.execute("INSERT INTO users (username, password, personal_salary_no, user_type) VALUES (?, ?, ?, ?)",
                        ('admin', pwd_hash, 'A001', 'admin'))
            cur.execute("INSERT INTO users (username, password, personal_salary_no, user_type) VALUES (?, ?, ?, ?)",
                        ('emp001', pwd_hash, 'E001', 'employee'))

        conn.commit()
        conn.close()
        print("✓ 数据库初始化完成")
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
        print(f"✗ 数据库初始化失败: {e}")
        raise


def _init_db_mysql():
    """MySQL 数据库初始化"""
    try:
        from db import MYSQL_CONFIG
        import pymysql
        from werkzeug.security import generate_password_hash

        config = dict(MYSQL_CONFIG)
        db_name = config.pop('database')

        conn = pymysql.connect(**config)
        cur = conn.cursor()

        cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            f"DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cur.execute(f"USE `{db_name}`")

        from models_schema_mysql import TABLES

        for table_name, table_sql in TABLES.items():
            try:
                cur.execute(table_sql)
                print(f"  ✓ 创建表: {table_name}")
            except Exception as e:
                print(f"  ✗ 表 {table_name} 创建失败: {e}")

        cur.execute("SELECT COUNT(*) FROM users")
        if cur.fetchone()[0] == 0:
            default_password = os.environ.get(
                'DEFAULT_PASSWORD', os.urandom(8).hex())
            pwd_hash = generate_password_hash(default_password)
            print(f"  生成的默认密码: {default_password}")
            print("  请在首次登录后及时修改密码！")
            cur.execute(
                "INSERT INTO users (username, password, personal_salary_no, user_type) "
                "VALUES (%s, %s, %s, %s)",
                ('admin', pwd_hash, 'A001', 'admin'))
            cur.execute(
                "INSERT INTO users (username, password, personal_salary_no, user_type) "
                "VALUES (%s, %s, %s, %s)",
                ('emp001', pwd_hash, 'E001', 'employee'))

        conn.commit()
        conn.close()
        print("✓ MySQL 数据库初始化完成")
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
        print(f"✗ MySQL 数据库初始化失败: {e}")
        raise


if __name__ == '__main__':
    init_db()
