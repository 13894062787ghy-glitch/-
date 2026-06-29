"""
MySQL 数据库建表语句
由 generate_mysql_schema.py 自动生成
"""

TABLES = {

    "announcement_reads": """
    CREATE TABLE IF NOT EXISTS `announcement_reads` (
        `id` INT AUTO_INCREMENT,
        `announcement_id` INT,
        `user_id` INT,
        `read_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "announcements": """
    CREATE TABLE IF NOT EXISTS `announcements` (
        `id` INT AUTO_INCREMENT,
        `title` VARCHAR(255) NOT NULL,
        `content` TEXT,
        `category` VARCHAR(255) DEFAULT '通知',
        `priority` VARCHAR(255) DEFAULT '普通',
        `target_type` VARCHAR(255) DEFAULT 'all',
        `target_dept` VARCHAR(255),
        `is_pinned` INT DEFAULT 0,
        `published_by` INT,
        `published_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `expires_at` VARCHAR(30),
        `status` VARCHAR(255) DEFAULT 'published',
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "approvals": """
    CREATE TABLE IF NOT EXISTS `approvals` (
        `id` INT AUTO_INCREMENT,
        `approval_no` VARCHAR(255),
        `approval_type` VARCHAR(255) NOT NULL,
        `related_id` INT,
        `applicant_no` VARCHAR(255),
        `applicant_name` VARCHAR(255),
        `department` VARCHAR(255),
        `title` VARCHAR(255),
        `content` TEXT,
        `status` VARCHAR(255) DEFAULT '待审批',
        `current_approver` VARCHAR(255),
        `approval_history` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `updated_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "asset_depreciation": """
    CREATE TABLE IF NOT EXISTS `asset_depreciation` (
        `id` INT AUTO_INCREMENT,
        `asset_id` INT,
        `asset_code` VARCHAR(255),
        `asset_name` VARCHAR(255),
        `depreciation_date` VARCHAR(30),
        `depreciation_amount` DECIMAL(15,2) DEFAULT 0,
        `accumulated_depreciation` DECIMAL(15,2) DEFAULT 0,
        `book_value` DECIMAL(15,2) DEFAULT 0,
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "asset_maintenance": """
    CREATE TABLE IF NOT EXISTS `asset_maintenance` (
        `id` INT AUTO_INCREMENT,
        `asset_id` INT,
        `asset_code` VARCHAR(255),
        `asset_name` VARCHAR(255),
        `maintenance_date` VARCHAR(30),
        `maintenance_type` VARCHAR(255),
        `maintenance_cost` DECIMAL(15,2) DEFAULT 0,
        `description` TEXT,
        `maintenance_company` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '已完成',
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "attachments": """
    CREATE TABLE IF NOT EXISTS `attachments` (
        `id` INT AUTO_INCREMENT,
        `filename` VARCHAR(255) NOT NULL,
        `original_name` VARCHAR(255),
        `file_path` VARCHAR(255) NOT NULL,
        `file_size` INT,
        `mime_type` VARCHAR(255),
        `related_type` VARCHAR(255),
        `related_id` INT,
        `uploaded_by` INT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "attendance": """
    CREATE TABLE IF NOT EXISTS `attendance` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255) NOT NULL,
        `employee_name` VARCHAR(255) NOT NULL,
        `attendance_date` VARCHAR(30) NOT NULL,
        `check_in_time` VARCHAR(30),
        `check_out_time` VARCHAR(30),
        `status` VARCHAR(255) DEFAULT '正常',
        `late_minutes` INT DEFAULT 0,
        `early_minutes` INT DEFAULT 0,
        `overtime_hours` VARCHAR(30) DEFAULT 0,
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "backup_records": """
    CREATE TABLE IF NOT EXISTS `backup_records` (
        `id` INT AUTO_INCREMENT,
        `backup_name` VARCHAR(255) NOT NULL,
        `file_path` VARCHAR(255) NOT NULL,
        `file_size` INT,
        `backup_type` VARCHAR(255) DEFAULT 'manual',
        `status` VARCHAR(255) DEFAULT 'success',
        `created_by` INT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "buyer_evaluations": """
    CREATE TABLE IF NOT EXISTS `buyer_evaluations` (
        `id` INT AUTO_INCREMENT,
        `evaluation_param` VARCHAR(255),
        `evaluation_value` DECIMAL(15,2) DEFAULT 0,
        `buyer_id` INT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "buyers": """
    CREATE TABLE IF NOT EXISTS `buyers` (
        `id` INT AUTO_INCREMENT,
        `buyer_name` VARCHAR(255) NOT NULL,
        `phone` VARCHAR(255),
        `home_address` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "checkins": """
    CREATE TABLE IF NOT EXISTS `checkins` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255),
        `checkin_date` VARCHAR(30),
        `checkin_time` VARCHAR(30),
        `checkout_time` VARCHAR(30),
        `location` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '正常',
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "cost_analyses": """
    CREATE TABLE IF NOT EXISTS `cost_analyses` (
        `id` INT AUTO_INCREMENT,
        `supplier` VARCHAR(255),
        `product_name` VARCHAR(255),
        `total_amount` DECIMAL(15,2) DEFAULT 0,
        `quantity` DECIMAL(15,2) DEFAULT 0,
        `unit_price` DECIMAL(15,2) DEFAULT 0,
        `analysis_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "department_expenses": """
    CREATE TABLE IF NOT EXISTS `department_expenses` (
        `id` INT AUTO_INCREMENT,
        `expense_name` VARCHAR(255),
        `expense_amount` DECIMAL(15,2) DEFAULT 0,
        `occur_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `recorder` VARCHAR(255),
        `record_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "departments": """
    CREATE TABLE IF NOT EXISTS `departments` (
        `id` INT AUTO_INCREMENT,
        `dept_no` VARCHAR(255),
        `dept_name` VARCHAR(255) NOT NULL,
        `parent_id` INT DEFAULT 0,
        `dept_head` VARCHAR(255),
        `phone` VARCHAR(255),
        `description` TEXT,
        `sort_order` INT DEFAULT 0,
        `status` VARCHAR(255) DEFAULT '在职',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "device_info": """
    CREATE TABLE IF NOT EXISTS `device_info` (
        `id` INT AUTO_INCREMENT,
        `device_code` VARCHAR(255),
        `device_name` VARCHAR(255) NOT NULL,
        `supplier` VARCHAR(255),
        `spec_model` VARCHAR(255),
        `unit_price` DECIMAL(15,2) DEFAULT 0,
        `manufacturer` VARCHAR(255),
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "device_inout": """
    CREATE TABLE IF NOT EXISTS `device_inout` (
        `id` INT AUTO_INCREMENT,
        `device_code` VARCHAR(255),
        `device_name` VARCHAR(255),
        `operation_type` VARCHAR(255),
        `recipient` VARCHAR(255),
        `quantity` INT DEFAULT 0,
        `source` VARCHAR(255),
        `destination` VARCHAR(255),
        `handler` VARCHAR(255),
        `operation_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "device_purchase": """
    CREATE TABLE IF NOT EXISTS `device_purchase` (
        `id` INT AUTO_INCREMENT,
        `device_code` VARCHAR(255),
        `device_name` VARCHAR(255),
        `purchase_quantity` INT DEFAULT 0,
        `purchase_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "device_stock": """
    CREATE TABLE IF NOT EXISTS `device_stock` (
        `id` INT AUTO_INCREMENT,
        `device_code` VARCHAR(255),
        `device_name` VARCHAR(255),
        `stock_quantity` INT DEFAULT 0,
        `device_status` VARCHAR(255) DEFAULT '正常',
        `critical_value` INT DEFAULT 0,
        `storage_location` VARCHAR(255),
        `remark` TEXT,
        `updated_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "documents": """
    CREATE TABLE IF NOT EXISTS `documents` (
        `id` INT AUTO_INCREMENT,
        `doc_no` VARCHAR(255),
        `title` VARCHAR(255) NOT NULL,
        `category` VARCHAR(255),
        `author` VARCHAR(255),
        `file_path` VARCHAR(255),
        `file_size` INT DEFAULT 0,
        `downloads` INT DEFAULT 0,
        `description` TEXT,
        `permission` VARCHAR(255) DEFAULT '全员可见',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "employee_points": """
    CREATE TABLE IF NOT EXISTS `employee_points` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255),
        `total_points` INT DEFAULT 0,
        `used_points` INT DEFAULT 0,
        `updated_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "employees": """
    CREATE TABLE IF NOT EXISTS `employees` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255) NOT NULL,
        `employee_name` VARCHAR(255) NOT NULL,
        `gender` VARCHAR(255),
        `birth_date` VARCHAR(30),
        `phone` VARCHAR(255),
        `email` VARCHAR(255),
        `id_card` VARCHAR(255),
        `department` VARCHAR(255),
        `position` VARCHAR(255),
        `hire_date` VARCHAR(30),
        `status` VARCHAR(255) DEFAULT '在职',
        `education` VARCHAR(255),
        `address` TEXT,
        `emergency_contact` VARCHAR(255),
        `emergency_phone` VARCHAR(255),
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "error_logs": """
    CREATE TABLE IF NOT EXISTS `error_logs` (
        `id` INT AUTO_INCREMENT,
        `error_type` VARCHAR(255),
        `error_message` VARCHAR(255),
        `traceback` VARCHAR(255),
        `path` VARCHAR(255),
        `method` VARCHAR(255),
        `user_id` INT,
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "feedbacks": """
    CREATE TABLE IF NOT EXISTS `feedbacks` (
        `id` INT AUTO_INCREMENT,
        `feedback_no` VARCHAR(255),
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `type` VARCHAR(255),
        `title` VARCHAR(255) NOT NULL,
        `content` TEXT,
        `is_anonymous` INT DEFAULT 0,
        `reply` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '待处理',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `reply_at` VARCHAR(30),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "fixed_assets": """
    CREATE TABLE IF NOT EXISTS `fixed_assets` (
        `id` INT AUTO_INCREMENT,
        `asset_code` VARCHAR(255) NOT NULL,
        `asset_name` VARCHAR(255) NOT NULL,
        `asset_type` VARCHAR(255),
        `brand` VARCHAR(255),
        `model` VARCHAR(255),
        `purchase_date` VARCHAR(30),
        `purchase_price` DECIMAL(15,2) DEFAULT 0,
        `depreciation_method` VARCHAR(255) DEFAULT '直线法',
        `useful_life` INT DEFAULT 5,
        `residual_value` DECIMAL(15,2) DEFAULT 0,
        `current_value` DECIMAL(15,2) DEFAULT 0,
        `location` VARCHAR(255),
        `responsible_person` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '在用',
        `department` VARCHAR(255),
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "inspection_requests": """
    CREATE TABLE IF NOT EXISTS `inspection_requests` (
        `id` INT AUTO_INCREMENT,
        `arrival_date` VARCHAR(30),
        `component_name` VARCHAR(255),
        `drawing_no` VARCHAR(255),
        `per_unit_quantity` DECIMAL(15,2) DEFAULT 0,
        `quantity` DECIMAL(15,2) DEFAULT 0,
        `inspection_result` VARCHAR(255),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "interviews": """
    CREATE TABLE IF NOT EXISTS `interviews` (
        `id` INT AUTO_INCREMENT,
        `resume_id` INT,
        `candidate_name` VARCHAR(30),
        `position_name` VARCHAR(255),
        `interview_date` VARCHAR(30),
        `interview_time` VARCHAR(30),
        `interviewer` VARCHAR(255),
        `location` VARCHAR(255),
        `round` VARCHAR(255) DEFAULT '初试',
        `result` VARCHAR(255) DEFAULT '待面试',
        `score` INT,
        `feedback` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "job_positions": """
    CREATE TABLE IF NOT EXISTS `job_positions` (
        `id` INT AUTO_INCREMENT,
        `position_name` VARCHAR(255) NOT NULL,
        `department` VARCHAR(255),
        `requirements` VARCHAR(255),
        `responsibilities` VARCHAR(255),
        `education` VARCHAR(255),
        `experience` VARCHAR(255),
        `salary_range` VARCHAR(255),
        `position_type` VARCHAR(255) DEFAULT '全职',
        `status` VARCHAR(255) DEFAULT '招聘中',
        `publish_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `closing_date` VARCHAR(30),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "leave_requests": """
    CREATE TABLE IF NOT EXISTS `leave_requests` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255) NOT NULL,
        `employee_name` VARCHAR(255) NOT NULL,
        `leave_type` VARCHAR(255) NOT NULL,
        `start_date` VARCHAR(30) NOT NULL,
        `end_date` VARCHAR(30) NOT NULL,
        `days` DECIMAL(15,2) NOT NULL,
        `reason` TEXT,
        `status` VARCHAR(255) DEFAULT '待审批',
        `approver` VARCHAR(255),
        `approve_date` VARCHAR(30),
        `approve_remark` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "login_logs": """
    CREATE TABLE IF NOT EXISTS `login_logs` (
        `id` INT AUTO_INCREMENT,
        `username` VARCHAR(255) NOT NULL,
        `status` VARCHAR(255) NOT NULL,
        `ip` VARCHAR(255),
        `user_agent` VARCHAR(255),
        `reason` TEXT,
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "meetings": """
    CREATE TABLE IF NOT EXISTS `meetings` (
        `id` INT AUTO_INCREMENT,
        `meeting_no` VARCHAR(255),
        `title` VARCHAR(255) NOT NULL,
        `room` VARCHAR(255),
        `meeting_date` VARCHAR(30),
        `start_time` VARCHAR(30),
        `end_time` VARCHAR(30),
        `organizer` VARCHAR(255),
        `participants` VARCHAR(255),
        `content` TEXT,
        `minutes` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '未开始',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "messages": """
    CREATE TABLE IF NOT EXISTS `messages` (
        `id` INT AUTO_INCREMENT,
        `sender_id` INT,
        `receiver_id` INT,
        `title` VARCHAR(255),
        `content` TEXT,
        `msg_type` VARCHAR(255) DEFAULT 'system',
        `is_read` INT DEFAULT 0,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "notifications": """
    CREATE TABLE IF NOT EXISTS `notifications` (
        `id` INT AUTO_INCREMENT,
        `receiver_no` VARCHAR(255),
        `receiver_name` VARCHAR(255),
        `type` VARCHAR(255) DEFAULT '系统',
        `title` VARCHAR(255) NOT NULL,
        `content` TEXT,
        `related_type` VARCHAR(255),
        `related_id` INT,
        `is_read` INT DEFAULT 0,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "onboarding": """
    CREATE TABLE IF NOT EXISTS `onboarding` (
        `id` INT AUTO_INCREMENT,
        `onboarding_no` VARCHAR(255),
        `candidate_name` VARCHAR(30),
        `phone` VARCHAR(255),
        `email` VARCHAR(255),
        `position` VARCHAR(255),
        `department` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '待入职',
        `offer_sent` INT DEFAULT 0,
        `documents` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "operation_logs": """
    CREATE TABLE IF NOT EXISTS `operation_logs` (
        `id` INT AUTO_INCREMENT,
        `user_id` INT,
        `username` VARCHAR(255),
        `action` VARCHAR(255) NOT NULL,
        `module` VARCHAR(255),
        `detail` TEXT,
        `target_id` INT,
        `target_type` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT 'success',
        `ip` VARCHAR(255),
        `user_agent` VARCHAR(255),
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "overtime_records": """
    CREATE TABLE IF NOT EXISTS `overtime_records` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255) NOT NULL,
        `employee_name` VARCHAR(255) NOT NULL,
        `overtime_date` VARCHAR(30) NOT NULL,
        `overtime_type` VARCHAR(30) NOT NULL,
        `start_time` VARCHAR(30),
        `end_time` VARCHAR(30),
        `hours` DECIMAL(15,2),
        `reason` TEXT,
        `status` VARCHAR(255) DEFAULT '待审批',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "performance_appraisals": """
    CREATE TABLE IF NOT EXISTS `performance_appraisals` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `appraisal_period` VARCHAR(255),
        `appraisal_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `evaluator` VARCHAR(255),
        `objectives_score` DECIMAL(15,2) DEFAULT 0,
        `performance_score` DECIMAL(15,2) DEFAULT 0,
        `attitude_score` DECIMAL(15,2) DEFAULT 0,
        `teamwork_score` DECIMAL(15,2) DEFAULT 0,
        `total_score` DECIMAL(15,2) DEFAULT 0,
        `grade` VARCHAR(255),
        `comments` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '待审核',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "performance_indicators": """
    CREATE TABLE IF NOT EXISTS `performance_indicators` (
        `id` INT AUTO_INCREMENT,
        `indicator_name` VARCHAR(255) NOT NULL,
        `category` VARCHAR(255),
        `weight` DECIMAL(15,2) DEFAULT 0,
        `description` TEXT,
        `status` VARCHAR(255) DEFAULT '启用',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "performance_logs": """
    CREATE TABLE IF NOT EXISTS `performance_logs` (
        `id` INT AUTO_INCREMENT,
        `path` VARCHAR(255) NOT NULL,
        `method` VARCHAR(255),
        `status_code` INT,
        `duration_ms` DECIMAL(15,2),
        `user_id` INT,
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "performance_objectives": """
    CREATE TABLE IF NOT EXISTS `performance_objectives` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `objective_title` VARCHAR(255),
        `objective_description` VARCHAR(255),
        `target` DECIMAL(15,2) DEFAULT 0,
        `actual` DECIMAL(15,2) DEFAULT 0,
        `completion_rate` DECIMAL(15,2) DEFAULT 0,
        `period` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '进行中',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "plan_tracking": """
    CREATE TABLE IF NOT EXISTS `plan_tracking` (
        `id` INT AUTO_INCREMENT,
        `drawing_no` VARCHAR(255),
        `material_name` VARCHAR(255),
        `unit` VARCHAR(255),
        `supplier_name` VARCHAR(255),
        `current_stock` DECIMAL(15,2) DEFAULT 0,
        `supply_quantity` DECIMAL(15,2) DEFAULT 0,
        `arrived_quantity` DECIMAL(15,2) DEFAULT 0,
        `purchase_status` VARCHAR(255),
        `quality_status` VARCHAR(255),
        `invoice_status` VARCHAR(255),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "point_exchanges": """
    CREATE TABLE IF NOT EXISTS `point_exchanges` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255),
        `item_id` INT,
        `item_name` VARCHAR(255),
        `points` INT,
        `status` VARCHAR(255) DEFAULT '待领取',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "points_mall": """
    CREATE TABLE IF NOT EXISTS `points_mall` (
        `id` INT AUTO_INCREMENT,
        `item_name` VARCHAR(255) NOT NULL,
        `points` INT DEFAULT 0,
        `stock` INT DEFAULT 0,
        `image` VARCHAR(255),
        `description` TEXT,
        `status` VARCHAR(255) DEFAULT '上架',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "position_changes": """
    CREATE TABLE IF NOT EXISTS `position_changes` (
        `id` INT AUTO_INCREMENT,
        `change_no` VARCHAR(255),
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `change_type` VARCHAR(255) NOT NULL,
        `old_dept` VARCHAR(255),
        `old_position` VARCHAR(255),
        `old_salary` DECIMAL(15,2) DEFAULT 0,
        `new_dept` VARCHAR(255),
        `new_position` VARCHAR(255),
        `new_salary` DECIMAL(15,2) DEFAULT 0,
        `effective_date` VARCHAR(30),
        `reason` TEXT,
        `approver` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '已生效',
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "product_contracts": """
    CREATE TABLE IF NOT EXISTS `product_contracts` (
        `id` INT AUTO_INCREMENT,
        `contract_no` VARCHAR(255),
        `contract_terms` VARCHAR(255),
        `supplier` VARCHAR(255),
        `total_amount` DECIMAL(15,2) DEFAULT 0,
        `sign_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "project_tasks": """
    CREATE TABLE IF NOT EXISTS `project_tasks` (
        `id` INT AUTO_INCREMENT,
        `project_id` INT,
        `task_name` VARCHAR(255) NOT NULL,
        `assignee` VARCHAR(255),
        `priority` VARCHAR(255) DEFAULT '中',
        `start_date` VARCHAR(30),
        `due_date` VARCHAR(30),
        `progress` INT DEFAULT 0,
        `description` TEXT,
        `status` VARCHAR(255) DEFAULT '待开始',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "projects": """
    CREATE TABLE IF NOT EXISTS `projects` (
        `id` INT AUTO_INCREMENT,
        `project_no` VARCHAR(255),
        `project_name` VARCHAR(255) NOT NULL,
        `project_type` VARCHAR(255),
        `manager` VARCHAR(255),
        `members` VARCHAR(255),
        `start_date` VARCHAR(30),
        `end_date` VARCHAR(30),
        `progress` INT DEFAULT 0,
        `budget` DECIMAL(15,2) DEFAULT 0,
        `cost` DECIMAL(15,2) DEFAULT 0,
        `description` TEXT,
        `status` VARCHAR(255) DEFAULT '进行中',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "purchase_plans": """
    CREATE TABLE IF NOT EXISTS `purchase_plans` (
        `id` INT AUTO_INCREMENT,
        `drawing_no` VARCHAR(255),
        `material_name` VARCHAR(255),
        `unit` VARCHAR(255),
        `quantity` DECIMAL(15,2) DEFAULT 0,
        `supplier` VARCHAR(255),
        `plan_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "quality_eval_params": """
    CREATE TABLE IF NOT EXISTS `quality_eval_params` (
        `id` INT AUTO_INCREMENT,
        `param_range` VARCHAR(255),
        `result_level` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "quality_performances": """
    CREATE TABLE IF NOT EXISTS `quality_performances` (
        `id` INT AUTO_INCREMENT,
        `supplier` VARCHAR(255),
        `buyer` VARCHAR(255),
        `product_name` VARCHAR(255),
        `order_quantity` DECIMAL(15,2) DEFAULT 0,
        `arrival_quantity` DECIMAL(15,2) DEFAULT 0,
        `unqualified_quantity` DECIMAL(15,2) DEFAULT 0,
        `compliance_rate` DECIMAL(15,2) DEFAULT 0,
        `qualified_rate` DECIMAL(15,2) DEFAULT 0,
        `score` DECIMAL(15,2) DEFAULT 0,
        `level` VARCHAR(255),
        `analysis_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "quality_rectification": """
    CREATE TABLE IF NOT EXISTS `quality_rectification` (
        `id` INT AUTO_INCREMENT,
        `quality_no` VARCHAR(255),
        `reason_analysis` VARCHAR(255),
        `measures` VARCHAR(255),
        `execute_date` VARCHAR(30),
        `send_date` VARCHAR(30),
        `receive_date` VARCHAR(30),
        `receive_feedback` VARCHAR(255),
        `supplier_signature` VARCHAR(255),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "reimbursements": """
    CREATE TABLE IF NOT EXISTS `reimbursements` (
        `id` INT AUTO_INCREMENT,
        `employee_no` VARCHAR(255) NOT NULL,
        `employee_name` VARCHAR(255) NOT NULL,
        `reimbursement_type` VARCHAR(255) NOT NULL,
        `amount` DECIMAL(15,2) NOT NULL,
        `apply_date` VARCHAR(30) NOT NULL,
        `description` TEXT,
        `attachments` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '待审批',
        `approver` VARCHAR(255),
        `approve_date` VARCHAR(30),
        `approve_amount` DECIMAL(15,2),
        `approve_remark` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "reminders": """
    CREATE TABLE IF NOT EXISTS `reminders` (
        `id` INT AUTO_INCREMENT,
        `reminder_type` VARCHAR(255),
        `target_id` INT,
        `title` VARCHAR(255),
        `content` TEXT,
        `remind_date` VARCHAR(30),
        `status` VARCHAR(255) DEFAULT 'pending',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "report_templates": """
    CREATE TABLE IF NOT EXISTS `report_templates` (
        `id` INT AUTO_INCREMENT,
        `name` VARCHAR(255) NOT NULL,
        `report_type` VARCHAR(255) NOT NULL,
        `columns` VARCHAR(255),
        `filters` VARCHAR(255),
        `is_default` INT DEFAULT 0,
        `user_id` INT,
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "reserve_quota": """
    CREATE TABLE IF NOT EXISTS `reserve_quota` (
        `id` INT AUTO_INCREMENT,
        `material_name` VARCHAR(255),
        `standard_quota` INT DEFAULT 0,
        `high_quota` INT DEFAULT 0,
        `low_quota` INT DEFAULT 0,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "resignations": """
    CREATE TABLE IF NOT EXISTS `resignations` (
        `id` INT AUTO_INCREMENT,
        `res_no` VARCHAR(255),
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `position` VARCHAR(255),
        `type` VARCHAR(255),
        `reason` TEXT,
        `apply_date` VARCHAR(30),
        `last_date` VARCHAR(30),
        `handover` VARCHAR(255),
        `handover_person` VARCHAR(255),
        `approver` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '待审批',
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "resumes": """
    CREATE TABLE IF NOT EXISTS `resumes` (
        `id` INT AUTO_INCREMENT,
        `candidate_name` VARCHAR(30) NOT NULL,
        `phone` VARCHAR(255),
        `email` VARCHAR(255),
        `gender` VARCHAR(255),
        `age` INT,
        `education` VARCHAR(255),
        `experience` VARCHAR(255),
        `position_applied` VARCHAR(255),
        `resume_file` VARCHAR(255),
        `apply_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `status` VARCHAR(255) DEFAULT '待筛选',
        `source` VARCHAR(255),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "rewards_punishments": """
    CREATE TABLE IF NOT EXISTS `rewards_punishments` (
        `id` INT AUTO_INCREMENT,
        `rp_no` VARCHAR(255),
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `type` VARCHAR(255) NOT NULL,
        `category` VARCHAR(255),
        `amount` DECIMAL(15,2) DEFAULT 0,
        `reason` TEXT,
        `rp_date` VARCHAR(30),
        `approver` VARCHAR(255),
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "roles": """
    CREATE TABLE IF NOT EXISTS `roles` (
        `id` INT AUTO_INCREMENT,
        `role_name` VARCHAR(255) NOT NULL,
        `role_code` VARCHAR(255),
        `description` TEXT,
        `permissions` VARCHAR(255),
        `status` VARCHAR(255) DEFAULT '启用',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "salary_allowance": """
    CREATE TABLE IF NOT EXISTS `salary_allowance` (
        `id` INT AUTO_INCREMENT,
        `allowance_type` VARCHAR(255),
        `allowance_name` VARCHAR(255),
        `standard_amount` DECIMAL(15,2),
        `description` TEXT,
        `effective_date` VARCHAR(30),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "salary_bank_transfer": """
    CREATE TABLE IF NOT EXISTS `salary_bank_transfer` (
        `id` INT AUTO_INCREMENT,
        `salary_id` INT,
        `employee_name` VARCHAR(255),
        `personal_salary_no` VARCHAR(255),
        `department_name` VARCHAR(255),
        `bank_account` VARCHAR(255),
        `net_salary` DECIMAL(15,2),
        `transfer_status` VARCHAR(255) DEFAULT 'pending',
        `transfer_date` VARCHAR(30),
        `remark` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "salary_config": """
    CREATE TABLE IF NOT EXISTS `salary_config` (
        `id` INT AUTO_INCREMENT,
        `item_code` VARCHAR(255),
        `item_name` VARCHAR(255),
        `item_type` VARCHAR(255),
        `is_deduction` INT DEFAULT 0,
        `default_value` DECIMAL(15,2) DEFAULT 0,
        `description` TEXT,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "salary_info": """
    CREATE TABLE IF NOT EXISTS `salary_info` (
        `id` INT AUTO_INCREMENT,
        `personal_salary_no` VARCHAR(255),
        `department_no` VARCHAR(255),
        `department_name` VARCHAR(255),
        `employee_name` VARCHAR(255) NOT NULL,
        `salary_year` INT,
        `salary_month` INT,
        `position_salary` DECIMAL(15,2) DEFAULT 0,
        `seniority_salary` DECIMAL(15,2) DEFAULT 0,
        `fixed_total` DECIMAL(15,2) DEFAULT 0,
        `performance_salary` DECIMAL(15,2) DEFAULT 0,
        `overtime_salary` VARCHAR(30) DEFAULT 0,
        `supplement_deduct` DECIMAL(15,2) DEFAULT 0,
        `one_child_subsidy` DECIMAL(15,2) DEFAULT 0,
        `housing_subsidy` DECIMAL(15,2) DEFAULT 0,
        `housing_fund` DECIMAL(15,2) DEFAULT 0,
        `endowment_insurance` DECIMAL(15,2) DEFAULT 0,
        `unemployment_insurance` DECIMAL(15,2) DEFAULT 0,
        `medical_insurance` DECIMAL(15,2) DEFAULT 0,
        `income_tax` DECIMAL(15,2) DEFAULT 0,
        `total_salary` DECIMAL(15,2) DEFAULT 0,
        `net_salary` DECIMAL(15,2) DEFAULT 0,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "supplier_products": """
    CREATE TABLE IF NOT EXISTS `supplier_products` (
        `id` INT AUTO_INCREMENT,
        `supplier_id` INT,
        `drawing_no` VARCHAR(255),
        `model` VARCHAR(255),
        `spec` VARCHAR(255),
        `unit_price` DECIMAL(15,2) DEFAULT 0,
        `proportion` DECIMAL(15,2) DEFAULT 0,
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "suppliers": """
    CREATE TABLE IF NOT EXISTS `suppliers` (
        `id` INT AUTO_INCREMENT,
        `supplier_name` VARCHAR(255) NOT NULL,
        `contact_person` VARCHAR(255),
        `person_in_charge` VARCHAR(255),
        `phone` VARCHAR(255),
        `zip_code` VARCHAR(255),
        `fax` VARCHAR(255),
        `address` TEXT,
        `supplier_type` VARCHAR(255),
        `quality_system` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "supply_plan_notices": """
    CREATE TABLE IF NOT EXISTS `supply_plan_notices` (
        `id` INT AUTO_INCREMENT,
        `supplier_name` VARCHAR(255),
        `material_name` VARCHAR(255),
        `spec_model` VARCHAR(255),
        `unit` VARCHAR(255),
        `supply_quantity` DECIMAL(15,2) DEFAULT 0,
        `arrival_date` VARCHAR(30),
        `unit_price` DECIMAL(15,2) DEFAULT 0,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "survey_records": """
    CREATE TABLE IF NOT EXISTS `survey_records` (
        `id` INT AUTO_INCREMENT,
        `survey_id` INT,
        `employee_no` VARCHAR(255),
        `answer` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "surveys": """
    CREATE TABLE IF NOT EXISTS `surveys` (
        `id` INT AUTO_INCREMENT,
        `survey_no` VARCHAR(255),
        `title` VARCHAR(255) NOT NULL,
        `type` VARCHAR(255) DEFAULT '投票',
        `description` TEXT,
        `options` VARCHAR(255),
        `end_date` VARCHAR(30),
        `is_anonymous` INT DEFAULT 1,
        `status` VARCHAR(255) DEFAULT '进行中',
        `creator` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "training_courses": """
    CREATE TABLE IF NOT EXISTS `training_courses` (
        `id` INT AUTO_INCREMENT,
        `course_name` VARCHAR(255) NOT NULL,
        `course_code` VARCHAR(255),
        `description` TEXT,
        `category` VARCHAR(255),
        `duration` INT DEFAULT 0,
        `level` VARCHAR(255) DEFAULT '初级',
        `trainer` VARCHAR(255),
        `max_participants` INT DEFAULT 20,
        `status` VARCHAR(255) DEFAULT '未开始',
        `start_date` VARCHAR(30),
        `end_date` VARCHAR(30),
        `location` VARCHAR(255),
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "training_materials": """
    CREATE TABLE IF NOT EXISTS `training_materials` (
        `id` INT AUTO_INCREMENT,
        `material_name` VARCHAR(255) NOT NULL,
        `course_id` INT,
        `course_name` VARCHAR(255),
        `file_path` VARCHAR(255),
        `file_type` VARCHAR(255),
        `upload_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `uploaded_by` VARCHAR(255),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "training_records": """
    CREATE TABLE IF NOT EXISTS `training_records` (
        `id` INT AUTO_INCREMENT,
        `course_id` INT,
        `course_name` VARCHAR(255),
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `enrollment_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        `attendance` VARCHAR(255) DEFAULT '未出勤',
        `completion_status` VARCHAR(255) DEFAULT '未完成',
        `score` INT,
        `certificate_no` VARCHAR(255),
        `remark` TEXT,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "unqualified_notices": """
    CREATE TABLE IF NOT EXISTS `unqualified_notices` (
        `id` INT AUTO_INCREMENT,
        `supplier_name` VARCHAR(255),
        `quality_no` VARCHAR(255),
        `department_opinion` VARCHAR(255),
        `return_date` VARCHAR(30),
        `handle_date` VARCHAR(30),
        `manager_signature` VARCHAR(255),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "users": """
    CREATE TABLE IF NOT EXISTS `users` (
        `id` INT AUTO_INCREMENT,
        `username` VARCHAR(255) NOT NULL,
        `password` VARCHAR(255) NOT NULL,
        `personal_salary_no` VARCHAR(255),
        `user_type` VARCHAR(255) NOT NULL DEFAULT 'employee',
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "webhook_configs": """
    CREATE TABLE IF NOT EXISTS `webhook_configs` (
        `id` INT AUTO_INCREMENT,
        `name` VARCHAR(255) NOT NULL,
        `url` VARCHAR(255) NOT NULL,
        `secret` VARCHAR(255),
        `events` VARCHAR(255),
        `updated_at` VARCHAR(30),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "webhook_logs": """
    CREATE TABLE IF NOT EXISTS `webhook_logs` (
        `id` INT AUTO_INCREMENT,
        `config_id` INT,
        `event` VARCHAR(255),
        `status` VARCHAR(255),
        `error` VARCHAR(255),
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "work_logs": """
    CREATE TABLE IF NOT EXISTS `work_logs` (
        `id` INT AUTO_INCREMENT,
        `log_type` VARCHAR(255) DEFAULT '日报',
        `employee_no` VARCHAR(255),
        `employee_name` VARCHAR(255),
        `department` VARCHAR(255),
        `log_date` VARCHAR(30),
        `content` TEXT,
        `plan` VARCHAR(255),
        `problem` VARCHAR(255),
        `remark` TEXT,
        `status` VARCHAR(255) DEFAULT '已提交',
        `created_at` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workflow_definitions": """
    CREATE TABLE IF NOT EXISTS `workflow_definitions` (
        `id` INT AUTO_INCREMENT,
        `name` VARCHAR(255) NOT NULL,
        `type` VARCHAR(255) DEFAULT 'approval',
        `status` VARCHAR(255) DEFAULT 'draft',
        `config` VARCHAR(255),
        `created_by` INT,
        `created_at` VARCHAR(30) NOT NULL,
        `updated_at` VARCHAR(30),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workflow_instances": """
    CREATE TABLE IF NOT EXISTS `workflow_instances` (
        `id` INT AUTO_INCREMENT,
        `definition_id` INT NOT NULL,
        `title` VARCHAR(255) NOT NULL,
        `status` VARCHAR(255) DEFAULT 'pending',
        `current_node` VARCHAR(255),
        `data` VARCHAR(255),
        `created_by` INT,
        `created_at` VARCHAR(30) NOT NULL,
        `updated_at` VARCHAR(30),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workflow_lines": """
    CREATE TABLE IF NOT EXISTS `workflow_lines` (
        `id` INT AUTO_INCREMENT,
        `definition_id` INT NOT NULL,
        `line_id` VARCHAR(255) NOT NULL,
        `source` VARCHAR(255) NOT NULL,
        `target` VARCHAR(255) NOT NULL,
        `label` VARCHAR(255),
        `condition` VARCHAR(255),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workflow_nodes": """
    CREATE TABLE IF NOT EXISTS `workflow_nodes` (
        `id` INT AUTO_INCREMENT,
        `definition_id` INT NOT NULL,
        `node_id` VARCHAR(255) NOT NULL,
        `name` VARCHAR(255),
        `type` VARCHAR(255),
        `assignee` INT,
        `position_x` DECIMAL(15,2),
        `position_y` DECIMAL(15,2),
        `config` VARCHAR(255),
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workflow_records": """
    CREATE TABLE IF NOT EXISTS `workflow_records` (
        `id` INT AUTO_INCREMENT,
        `instance_id` INT NOT NULL,
        `user_id` INT,
        `action` VARCHAR(255) NOT NULL,
        `comment` VARCHAR(255),
        `created_at` VARCHAR(30) NOT NULL,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

    "workshop_plans": """
    CREATE TABLE IF NOT EXISTS `workshop_plans` (
        `id` INT AUTO_INCREMENT,
        `drawing_no` VARCHAR(255),
        `model` VARCHAR(255),
        `product_name` VARCHAR(255),
        `quantity` DECIMAL(15,2) DEFAULT 0,
        `unit` VARCHAR(255),
        `workshop_name` VARCHAR(255),
        `plan_date` VARCHAR(30) DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (`id`)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,

}
