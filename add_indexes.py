"""
数据库索引优化脚本
为核心业务表添加索引，提升查询性能
支持 SQLite 和 MySQL 两种数据库
"""
import os
import sys
import time

import models as db_model
from config import config

DB_TYPE = config.DB_TYPE


def create_index_sqlite():
    """为SQLite数据库创建索引"""
    conn = db_model.get_conn()
    cur = conn.cursor()

    indexes = [
        # salary_info 表索引
        ('idx_salary_personal_no', 'salary_info', 'personal_salary_no'),
        ('idx_salary_department', 'salary_info', 'department_name'),
        ('idx_salary_year_month', 'salary_info', 'salary_year, salary_month'),
        ('idx_salary_employee_name', 'salary_info', 'employee_name'),

        # employees 表索引
        ('idx_emp_department', 'employees', 'department'),
        ('idx_emp_status', 'employees', 'status'),
        ('idx_emp_name', 'employees', 'employee_name'),

        # attendance 表索引
        ('idx_att_employee_no', 'attendance', 'employee_no'),
        ('idx_att_date', 'attendance', 'attendance_date'),
        ('idx_att_status', 'attendance', 'status'),
        ('idx_att_emp_date', 'attendance', 'employee_no, attendance_date'),

        # leave_requests 表索引
        ('idx_leave_employee_no', 'leave_requests', 'employee_no'),
        ('idx_leave_status', 'leave_requests', 'status'),
        ('idx_leave_created', 'leave_requests', 'created_at'),

        # reimbursements 表索引
        ('idx_reimb_employee_no', 'reimbursements', 'employee_no'),
        ('idx_reimb_status', 'reimbursements', 'status'),
        ('idx_reimb_created', 'reimbursements', 'created_at'),

        # device_stock 表索引
        ('idx_stock_code', 'device_stock', 'device_code'),
        ('idx_stock_status', 'device_stock', 'device_status'),

        # device_info 表索引
        ('idx_device_code', 'device_info', 'device_code'),
        ('idx_device_supplier', 'device_info', 'supplier'),

        # suppliers 表索引
        ('idx_supplier_name', 'suppliers', 'supplier_name'),
        ('idx_supplier_type', 'suppliers', 'supplier_type'),

        # purchase_plans 表索引
        ('idx_purchase_status', 'purchase_plans', 'status'),
        ('idx_purchase_date', 'purchase_plans', 'created_at'),

        # performance_appraisals 表索引
        ('idx_perf_employee_no', 'performance_appraisals', 'employee_no'),
        ('idx_perf_period', 'performance_appraisals', 'appraisal_period'),

        # performance_objectives 表索引
        ('idx_obj_employee_no', 'performance_objectives', 'employee_no'),
        ('idx_obj_status', 'performance_objectives', 'status'),

        # training_records 表索引
        ('idx_train_employee_no', 'training_records', 'employee_no'),
        ('idx_train_course_id', 'training_records', 'course_id'),

        # work_logs 表索引
        ('idx_worklog_employee_no', 'work_logs', 'employee_no'),
        ('idx_worklog_date', 'work_logs', 'log_date'),

        # notifications 表索引
        ('idx_notif_user_id', 'notifications', 'user_id'),
        ('idx_notif_read', 'notifications', 'is_read'),

        # operation_logs 表索引
        ('idx_oplog_user', 'operation_logs', 'username'),
        ('idx_oplog_time', 'operation_logs', 'created_at'),
        ('idx_oplog_action', 'operation_logs', 'action'),

        # login_logs 表索引
        ('idx_login_user', 'login_logs', 'username'),
        ('idx_login_time', 'login_logs', 'login_time'),
        ('idx_login_ip', 'login_logs', 'ip_address'),
    ]

    created_count = 0
    skipped_count = 0
    start_time = time.time()

    print(f"数据库类型: SQLite")
    print(f"开始创建索引，共 {len(indexes)} 个...")
    print("-" * 60)

    for idx_name, table, columns in indexes:
        try:
            cur.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table} ({columns})")
            created_count += 1
            print(f"  [OK] {idx_name} ON {table} ({columns})")
        except Exception as e:
            skipped_count += 1
            print(f"  [SKIP] {idx_name}: {e}")

    conn.commit()
    conn.close()

    elapsed = time.time() - start_time
    print("-" * 60)
    print(f"索引创建完成: 成功 {created_count} 个, 跳过 {skipped_count} 个")
    print(f"耗时: {elapsed:.2f} 秒")

    return created_count


def create_index_mysql():
    """为MySQL数据库创建索引"""
    conn = db_model.get_conn()
    cur = conn.cursor()

    indexes = [
        # salary_info 表索引
        ('idx_salary_personal_no', 'salary_info', 'personal_salary_no'),
        ('idx_salary_department', 'salary_info', 'department_name'),
        ('idx_salary_year_month', 'salary_info', 'salary_year, salary_month'),
        ('idx_salary_employee_name', 'salary_info', 'employee_name'),

        # employees 表索引
        ('idx_emp_department', 'employees', 'department'),
        ('idx_emp_status', 'employees', 'status'),
        ('idx_emp_name', 'employees', 'employee_name'),

        # attendance 表索引
        ('idx_att_employee_no', 'attendance', 'employee_no'),
        ('idx_att_date', 'attendance', 'attendance_date'),
        ('idx_att_status', 'attendance', 'status'),
        ('idx_att_emp_date', 'attendance', 'employee_no, attendance_date'),

        # leave_requests 表索引
        ('idx_leave_employee_no', 'leave_requests', 'employee_no'),
        ('idx_leave_status', 'leave_requests', 'status'),
        ('idx_leave_created', 'leave_requests', 'created_at'),

        # reimbursements 表索引
        ('idx_reimb_employee_no', 'reimbursements', 'employee_no'),
        ('idx_reimb_status', 'reimbursements', 'status'),
        ('idx_reimb_created', 'reimbursements', 'created_at'),

        # device_stock 表索引
        ('idx_stock_code', 'device_stock', 'device_code'),
        ('idx_stock_status', 'device_stock', 'device_status'),

        # device_info 表索引
        ('idx_device_code', 'device_info', 'device_code'),
        ('idx_device_supplier', 'device_info', 'supplier'),

        # suppliers 表索引
        ('idx_supplier_name', 'suppliers', 'supplier_name'),
        ('idx_supplier_type', 'suppliers', 'supplier_type'),

        # performance_appraisals 表索引
        ('idx_perf_employee_no', 'performance_appraisals', 'employee_no'),

        # performance_objectives 表索引
        ('idx_obj_employee_no', 'performance_objectives', 'employee_no'),
        ('idx_obj_status', 'performance_objectives', 'status'),

        # training_records 表索引
        ('idx_train_employee_no', 'training_records', 'employee_no'),

        # work_logs 表索引
        ('idx_worklog_employee_no', 'work_logs', 'employee_no'),

        # operation_logs 表索引
        ('idx_oplog_user', 'operation_logs', 'username'),
        ('idx_oplog_time', 'operation_logs', 'created_at'),
        ('idx_oplog_action', 'operation_logs', 'action'),

        # login_logs 表索引
        ('idx_login_user', 'login_logs', 'username'),
        ('idx_login_time', 'login_logs', 'login_time'),
        ('idx_login_ip', 'login_logs', 'ip_address'),
    ]

    created_count = 0
    skipped_count = 0
    start_time = time.time()

    print(f"数据库类型: MySQL")
    print(f"开始创建索引，共 {len(indexes)} 个...")
    print("-" * 60)

    for idx_name, table, columns in indexes:
        try:
            cur.execute(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table} ({columns})")
            created_count += 1
            print(f"  [OK] {idx_name} ON {table} ({columns})")
        except Exception as e:
            if 'Duplicate key name' in str(e) or 'exists' in str(e).lower():
                skipped_count += 1
                print(f"  [SKIP] {idx_name}: 已存在")
            else:
                skipped_count += 1
                print(f"  [ERROR] {idx_name}: {e}")

    conn.commit()
    conn.close()

    elapsed = time.time() - start_time
    print("-" * 60)
    print(f"索引创建完成: 成功 {created_count} 个, 跳过 {skipped_count} 个")
    print(f"耗时: {elapsed:.2f} 秒")

    return created_count


def list_indexes():
    """列出当前数据库的索引"""
    conn = db_model.get_conn()
    cur = conn.cursor()

    print("\n当前数据库索引列表:")
    print("-" * 60)

    if DB_TYPE == 'sqlite':
        tables = cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        ).fetchall()
        for (table_name,) in tables:
            indexes = cur.execute(f"PRAGMA index_list({table_name})").fetchall()
            if indexes:
                print(f"\n表: {table_name}")
                for idx in indexes:
                    idx_name = idx[1]
                    idx_info = cur.execute(f"PRAGMA index_info({idx_name})").fetchall()
                    cols = ', '.join(info[2] for info in idx_info)
                    print(f"  - {idx_name} ({cols})")
    else:
        cur.execute("SHOW TABLES")
        tables = cur.fetchall()
        for (table_name,) in tables:
            cur.execute(f"SHOW INDEX FROM {table_name}")
            indexes = cur.fetchall()
            if len(indexes) > 1:  # 排除主键
                print(f"\n表: {table_name}")
                seen = set()
                for idx in indexes:
                    idx_name = idx[2]
                    if idx_name != 'PRIMARY' and idx_name not in seen:
                        seen.add(idx_name)
                        cols = [i[4] for i in indexes if i[2] == idx_name]
                        print(f"  - {idx_name} ({', '.join(cols)})")

    conn.close()


if __name__ == '__main__':
    print("=" * 60)
    print("  数据库索引优化工具")
    print("=" * 60)

    if len(sys.argv) > 1 and sys.argv[1] == 'list':
        list_indexes()
    else:
        if DB_TYPE == 'sqlite':
            create_index_sqlite()
        elif DB_TYPE == 'mysql':
            create_index_mysql()
        else:
            print(f"不支持的数据库类型: {DB_TYPE}")
            sys.exit(1)

        print("\n" + "=" * 60)
        print("  索引优化完成！")
        print("=" * 60)
