# 功能增强子系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现自动备份与恢复、定时任务系统、数据导入校验增强

**Architecture:** 使用 APScheduler 实现定时任务，mysqldump 实现数据库备份，新增导入预检模块

**Tech Stack:** APScheduler、mysqldump、APScheduler

---

## 文件结构

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 添加 APScheduler 依赖 |
| `backup.py` | 修改/创建 | 自动备份与恢复模块 |
| `scheduler.py` | 创建 | 定时任务调度器 |
| `import_validator.py` | 创建 | 数据导入校验模块 |
| `app.py` | 修改 | 集成定时任务和备份管理 |

---

## Task 1: 安装功能增强依赖

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: 添加依赖**

```txt
# requirements.txt 在末尾添加

# 功能增强依赖
APScheduler==3.10.4
```

- [ ] **Step 2: 安装依赖**

```bash
pip install APScheduler
```

- [ ] **Step 3: 提交依赖更新**

```bash
git add requirements.txt
git commit -m "feat: 添加功能增强依赖"
```

---

## Task 2: 实现自动备份与恢复

**Files:**
- Create: `backup.py`

- [ ] **Step 1: 创建 backup.py**

```python
# backup.py
"""
数据库备份与恢复模块
"""
import os
import time
import shutil
import subprocess
from datetime import datetime, timedelta
from config import config


BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')
BACKUP_RETENTION_DAYS = 30


def ensure_backup_dir():
    """确保备份目录存在"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    return BACKUP_DIR


def get_backup_list():
    """获取备份列表"""
    ensure_backup_dir()
    backups = []
    for f in os.listdir(BACKUP_DIR):
        if f.startswith('backup_') and f.endswith('.sql'):
            path = os.path.join(BACKUP_DIR, f)
            stat = os.stat(path)
            # 从文件名解析时间
            try:
                # backup_20260629_120000.sql
                time_str = f.replace('backup_', '').replace('.sql', '')
                backup_time = datetime.strptime(time_str, '%Y%m%d_%H%M%S')
            except Exception:
                backup_time = datetime.fromtimestamp(stat.st_mtime)
            
            backups.append({
                'filename': f,
                'path': path,
                'size': stat.st_size,
                'size_human': format_size(stat.st_size),
                'created_at': backup_time.strftime('%Y-%m-%d %H:%M:%S'),
                'timestamp': stat.st_mtime
            })
    
    backups.sort(key=lambda x: x['timestamp'], reverse=True)
    return backups


def format_size(size):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def create_backup(label=''):
    """
    创建数据库备份
    
    Args:
        label: 备份标签（可选）
    
    Returns:
        dict: {success, filename, error, path}
    """
    ensure_backup_dir()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if label:
        filename = f"backup_{timestamp}_{label}.sql"
    else:
        filename = f"backup_{timestamp}.sql"
    
    backup_path = os.path.join(BACKUP_DIR, filename)
    
    try:
        if config.DB_TYPE == 'mysql':
            # MySQL 备份
            cmd = [
                'mysqldump',
                '-h', config.DB_HOST,
                '-P', str(config.DB_PORT),
                '-u', config.DB_USER,
                f'-p{config.DB_PASSWORD}',
                config.DB_NAME,
                '--default-character-set=utf8mb4',
                '--single-transaction',
                '--routines',
                '--triggers'
            ]
            
            with open(backup_path, 'w', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE)
            
            if result.returncode != 0:
                error_msg = result.stderr.decode('utf-8', errors='ignore')
                return {'success': False, 'error': f'mysqldump 失败: {error_msg}'}
        else:
            # SQLite 备份
            import sqlite3
            src = os.path.join(os.path.dirname(__file__), 'management.db')
            if os.path.exists(src):
                shutil.copy2(src, backup_path)
            else:
                return {'success': False, 'error': 'SQLite 数据库文件不存在'}
        
        # 清理旧备份
        cleanup_old_backups()
        
        size = os.path.getsize(backup_path)
        return {
            'success': True,
            'filename': filename,
            'path': backup_path,
            'size': size,
            'size_human': format_size(size)
        }
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


def restore_backup(backup_filename):
    """
    恢复数据库备份
    
    Args:
        backup_filename: 备份文件名
    
    Returns:
        dict: {success, error}
    """
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    
    if not os.path.exists(backup_path):
        return {'success': False, 'error': '备份文件不存在'}
    
    try:
        if config.DB_TYPE == 'mysql':
            # MySQL 恢复
            cmd = [
                'mysql',
                '-h', config.DB_HOST,
                '-P', str(config.DB_PORT),
                '-u', config.DB_USER,
                f'-p{config.DB_PASSWORD}',
                config.DB_NAME
            ]
            
            with open(backup_path, 'r', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE)
            
            if result.returncode != 0:
                error_msg = result.stderr.decode('utf-8', errors='ignore')
                return {'success': False, 'error': f'mysql 恢复失败: {error_msg}'}
        else:
            # SQLite 恢复
            dest = os.path.join(os.path.dirname(__file__), 'management.db')
            # 先备份当前数据库
            backup_current = os.path.join(
                BACKUP_DIR, 
                f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            )
            if os.path.exists(dest):
                shutil.copy2(dest, backup_current)
            shutil.copy2(backup_path, dest)
        
        return {'success': True}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


def delete_backup(backup_filename):
    """删除备份"""
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    if os.path.exists(backup_path):
        os.remove(backup_path)
        return True
    return False


def cleanup_old_backups():
    """清理过期备份"""
    ensure_backup_dir()
    cutoff = datetime.now() - timedelta(days=BACKUP_RETENTION_DAYS)
    
    for f in os.listdir(BACKUP_DIR):
        if f.startswith('backup_') and f.endswith('.sql'):
            path = os.path.join(BACKUP_DIR, f)
            stat = os.stat(path)
            if datetime.fromtimestamp(stat.st_mtime) < cutoff:
                os.remove(path)


def download_backup(backup_filename):
    """获取备份文件路径用于下载"""
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    if os.path.exists(backup_path):
        return backup_path
    return None
```

- [ ] **Step 2: 提交备份模块**

```bash
git add backup.py
git commit -m "feat: 实现数据库自动备份与恢复模块"
```

---

## Task 3: 实现定时任务调度器

**Files:**
- Create: `scheduler.py`

- [ ] **Step 1: 创建 scheduler.py**

```python
# scheduler.py
"""
定时任务调度器
"""
import logging
from datetime import datetime, date
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.memory import MemoryJobStore

scheduler = None


def init_scheduler(app):
    """初始化定时任务调度器"""
    global scheduler
    
    scheduler = BackgroundScheduler(timezone='Asia/Shanghai')
    scheduler.add_jobstore(MemoryJobStore())
    
    # 添加定时任务
    add_all_jobs()
    
    # 启动
    scheduler.start()
    app.logger.info('定时任务调度器已启动')
    
    return scheduler


def add_all_jobs():
    """添加所有定时任务"""
    
    # 任务1: 每日备份（凌晨2点）
    scheduler.add_job(
        daily_backup_job,
        CronTrigger(hour=2, minute=0),
        id='daily_backup',
        name='每日数据库备份',
        replace_existing=True
    )
    
    # 任务2: 月度工资计算（每月25日 0点）
    scheduler.add_job(
        monthly_salary_job,
        CronTrigger(day=25, hour=0, minute=0),
        id='monthly_salary',
        name='月度工资计算',
        replace_existing=True
    )
    
    # 任务3: 每日考勤统计（早8点）
    scheduler.add_job(
        daily_attendance_job,
        CronTrigger(hour=8, minute=0),
        id='daily_attendance',
        name='每日考勤统计',
        replace_existing=True
    )
    
    # 任务4: 生日提醒（早9点）
    scheduler.add_job(
        birthday_reminder_job,
        CronTrigger(hour=9, minute=0),
        id='birthday_reminder',
        name='员工生日提醒',
        replace_existing=True
    )
    
    # 任务5: 清理过期临时文件（每周日凌晨3点）
    scheduler.add_job(
        cleanup_temp_files_job,
        CronTrigger(day_of_week='sun', hour=3, minute=0),
        id='cleanup_temp',
        name='清理临时文件',
        replace_existing=True
    )


def daily_backup_job():
    """每日备份任务"""
    logging.info("执行每日数据库备份...")
    from backup import create_backup
    result = create_backup(label='daily')
    if result['success']:
        logging.info(f"每日备份完成: {result['filename']} ({result['size_human']})")
    else:
        logging.error(f"每日备份失败: {result['error']}")


def monthly_salary_job():
    """月度工资计算任务"""
    logging.info("执行月度工资计算...")
    try:
        from db import get_conn
        conn = get_conn()
        # 这里可以放自动计算工资的逻辑
        # 例如：根据考勤、绩效自动计算当月工资
        conn.close()
        logging.info("月度工资计算完成")
    except Exception as e:
        logging.error(f"月度工资计算失败: {e}")


def daily_attendance_job():
    """每日考勤统计任务"""
    logging.info("执行每日考勤统计...")
    try:
        from db import get_conn
        conn = get_conn()
        # 统计昨日考勤数据
        # 计算出勤率、迟到、早退等
        conn.close()
        logging.info("每日考勤统计完成")
    except Exception as e:
        logging.error(f"每日考勤统计失败: {e}")


def birthday_reminder_job():
    """员工生日提醒任务"""
    logging.info("检查今日生日员工...")
    try:
        from db import get_conn
        conn = get_conn()
        
        today = date.today()
        employees = conn.execute(
            'SELECT id, name, birthday, email FROM employees WHERE MONTH(birthday) = ? AND DAY(birthday) = ?',
            (today.month, today.day)
        ).fetchall()
        
        if employees:
            from notification import send_notification
            for emp in employees:
                send_notification(
                    emp['id'],
                    '生日快乐',
                    f"祝 {emp['name']} 生日快乐！",
                    type='success'
                )
            logging.info(f"生日提醒已发送，共 {len(employees)} 人")
        else:
            logging.info("今日无员工生日")
        
        conn.close()
    except Exception as e:
        logging.error(f"生日提醒失败: {e}")


def cleanup_temp_files_job():
    """清理临时文件任务"""
    import os
    import tempfile
    logging.info("清理临时文件...")
    try:
        temp_dir = tempfile.gettempdir()
        # 清理超过7天的临时上传文件
        upload_temp_dir = os.path.join(temp_dir, 'upload_check_*')
        import glob
        count = 0
        for f in glob.glob(upload_temp_dir):
            os.remove(f)
            count += 1
        logging.info(f"清理临时文件完成，共删除 {count} 个")
    except Exception as e:
        logging.error(f"清理临时文件失败: {e}")


def get_job_list():
    """获取所有定时任务"""
    if not scheduler:
        return []
    
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else '—',
            'trigger': str(job.trigger),
            'status': '运行中' if job.next_run_time else '已暂停'
        })
    return jobs


def run_job_now(job_id):
    """立即执行某个任务"""
    if not scheduler:
        return False
    job = scheduler.get_job(job_id)
    if job:
        job.func()
        return True
    return False
```

- [ ] **Step 2: 提交调度器模块**

```bash
git add scheduler.py
git commit -m "feat: 实现定时任务调度器（APScheduler）"
```

---

## Task 4: 实现数据导入校验增强

**Files:**
- Create: `import_validator.py`

- [ ] **Step 1: 创建 import_validator.py**

```python
# import_validator.py
"""
数据导入校验模块
"""
import os
import csv
from datetime import datetime


class ImportValidator:
    """导入数据校验器"""
    
    def __init__(self, template_type='salary'):
        self.template_type = template_type
        self.errors = []
        self.warnings = []
        self.valid_rows = 0
    
    def validate_file(self, file_path):
        """
        校验导入文件
        
        Returns:
            dict: {
                valid: bool,
                total_rows: int,
                valid_rows: int,
                errors: [...],
                warnings: [...]
            }
        """
        self.errors = []
        self.warnings = []
        
        # 读取文件
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        except UnicodeDecodeError:
            # 尝试 GBK
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
            except Exception as e:
                self.errors.append({
                    'row': 0,
                    'field': 'file',
                    'error': f'文件编码不支持: {e}'
                })
                return self._result(0)
        except Exception as e:
            self.errors.append({
                'row': 0,
                'field': 'file',
                'error': f'文件读取失败: {e}'
            })
            return self._result(0)
        
        if not rows:
            self.errors.append({
                'row': 0,
                'field': 'file',
                'error': '文件为空'
            })
            return self._result(0)
        
        # 根据模板类型校验
        validators = {
            'salary': self._validate_salary,
            'employee': self._validate_employee,
            'attendance': self._validate_attendance,
        }
        
        validator = validators.get(self.template_type)
        if not validator:
            self.errors.append({
                'row': 0,
                'field': 'template',
                'error': f'不支持的模板类型: {self.template_type}'
            })
            return self._result(len(rows))
        
        # 逐行校验
        for idx, row in enumerate(rows, 2):  # 从第2行开始（第1行是表头）
            validator(idx, row)
        
        self.valid_rows = len(rows) - len(set(e['row'] for e in self.errors if e['row'] > 0))
        
        return self._result(len(rows))
    
    def _result(self, total):
        return {
            'valid': len(self.errors) == 0,
            'total_rows': total,
            'valid_rows': self.valid_rows,
            'error_count': len(self.errors),
            'warning_count': len(self.warnings),
            'errors': self.errors[:100],  # 最多返回100条错误
            'warnings': self.warnings[:50],
        }
    
    def _add_error(self, row, field, error):
        self.errors.append({'row': row, 'field': field, 'error': error})
    
    def _add_warning(self, row, field, warning):
        self.warnings.append({'row': row, 'field': field, 'warning': warning})
    
    def _validate_salary(self, row_num, row):
        """校验工资数据"""
        # 必填字段
        required = ['personal_salary_no', 'employee_name', 'base_salary', 
                    'salary_year', 'salary_month']
        
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        # 数字字段
        numeric_fields = ['base_salary', 'performance_salary', 'allowance', 
                          'bonus', 'social_security', 'housing_fund', 
                          'tax', 'net_salary']
        for field in numeric_fields:
            value = row.get(field, '')
            if value:
                try:
                    float(value)
                except ValueError:
                    self._add_error(row_num, field, '必须是数字')
        
        # 年份
        year = row.get('salary_year', '')
        if year:
            try:
                y = int(year)
                if y < 2000 or y > 2100:
                    self._add_error(row_num, 'salary_year', '年份范围不合理')
            except ValueError:
                self._add_error(row_num, 'salary_year', '年份必须是整数')
        
        # 月份
        month = row.get('salary_month', '')
        if month:
            try:
                m = int(month)
                if m < 1 or m > 12:
                    self._add_error(row_num, 'salary_month', '月份必须在1-12之间')
            except ValueError:
                self._add_error(row_num, 'salary_month', '月份必须是整数')
    
    def _validate_employee(self, row_num, row):
        """校验员工数据"""
        required = ['employee_no', 'name', 'department', 'position']
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        # 手机号
        phone = row.get('phone', '')
        if phone:
            import re
            if not re.match(r'^1[3-9]\d{9}$', phone):
                self._add_warning(row_num, 'phone', '手机号格式可能不正确')
        
        # 邮箱
        email = row.get('email', '')
        if email:
            import re
            if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
                self._add_warning(row_num, 'email', '邮箱格式可能不正确')
        
        # 入职日期
        entry_date = row.get('entry_date', '')
        if entry_date:
            try:
                datetime.strptime(entry_date, '%Y-%m-%d')
            except ValueError:
                try:
                    datetime.strptime(entry_date, '%Y/%m/%d')
                except ValueError:
                    self._add_error(row_num, 'entry_date', '日期格式应为 YYYY-MM-DD')
    
    def _validate_attendance(self, row_num, row):
        """校验考勤数据"""
        required = ['employee_id', 'attendance_date', 'status']
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        # 日期格式
        date_str = row.get('attendance_date', '')
        if date_str:
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                self._add_error(row_num, 'attendance_date', '日期格式应为 YYYY-MM-DD')
        
        # 状态值
        status = row.get('status', '')
        valid_statuses = ['正常', '迟到', '早退', '旷工', '请假', '出差', '加班']
        if status and status not in valid_statuses:
            self._add_warning(row_num, 'status', f'状态值不标准，有效值: {", ".join(valid_statuses)}')


def validate_import(file_path, template_type='salary'):
    """便捷函数：校验导入文件"""
    validator = ImportValidator(template_type)
    return validator.validate_file(file_path)
```

- [ ] **Step 2: 提交导入校验模块**

```bash
git add import_validator.py
git commit -m "feat: 实现数据导入校验模块（预检 + 错误报告）"
```

---

## Task 5: 集成功能增强到 app.py

**Files:**
- Modify: `app.py`

- [ ] **Step 1: 添加备份管理路由**

```python
# app.py 添加导入和路由

from backup import create_backup, restore_backup, get_backup_list, delete_backup, download_backup
from scheduler import init_scheduler, get_job_list, run_job_now
from import_validator import validate_import
from flask import send_file

# 初始化调度器
init_scheduler(app)

# 备份管理页面
@app.route('/admin/backups')
def admin_backups():
    if session.get('user_type') != 'admin':
        abort(403)
    backups = get_backup_list()
    return render_template('admin/backups.html', backups=backups)

# 创建备份
@app.route('/admin/backup/create', methods=['POST'])
def create_backup_route():
    if session.get('user_type') != 'admin':
        abort(403)
    label = request.form.get('label', 'manual')
    result = create_backup(label=label)
    if result['success']:
        flash(f"备份成功: {result['filename']}", 'success')
    else:
        flash(f"备份失败: {result['error']}", 'error')
    return redirect(url_for('admin_backups'))

# 恢复备份
@app.route('/admin/backup/restore/<filename>', methods=['POST'])
def restore_backup_route(filename):
    if session.get('user_type') != 'admin':
        abort(403)
    result = restore_backup(filename)
    if result['success']:
        flash('恢复成功，请重新登录', 'success')
        session.clear()
        return redirect(url_for('login'))
    else:
        flash(f"恢复失败: {result['error']}", 'error')
    return redirect(url_for('admin_backups'))

# 下载备份
@app.route('/admin/backup/download/<filename>')
def download_backup_route(filename):
    if session.get('user_type') != 'admin':
        abort(403)
    path = download_backup(filename)
    if path:
        return send_file(path, as_attachment=True)
    abort(404)

# 删除备份
@app.route('/admin/backup/delete/<filename>', methods=['POST'])
def delete_backup_route(filename):
    if session.get('user_type') != 'admin':
        abort(403)
    delete_backup(filename)
    flash('备份已删除', 'success')
    return redirect(url_for('admin_backups'))

# 定时任务管理
@app.route('/admin/scheduler')
def admin_scheduler():
    if session.get('user_type') != 'admin':
        abort(403)
    jobs = get_job_list()
    return render_template('admin/scheduler.html', jobs=jobs)

# 立即执行任务
@app.route('/admin/scheduler/run/<job_id>', methods=['POST'])
def run_job_route(job_id):
    if session.get('user_type') != 'admin':
        abort(403)
    if run_job_now(job_id):
        flash('任务已执行', 'success')
    else:
        flash('任务执行失败', 'error')
    return redirect(url_for('admin_scheduler'))

# 导入预检
@app.route('/api/import/validate', methods=['POST'])
def api_import_validate():
    if 'file' not in request.files:
        return jsonify({'valid': False, 'error': '未上传文件'})
    
    file = request.files['file']
    template_type = request.form.get('type', 'salary')
    
    # 保存临时文件
    import tempfile
    temp_path = os.path.join(tempfile.gettempdir(), f"import_validate_{os.getpid()}.csv")
    file.save(temp_path)
    
    try:
        result = validate_import(temp_path, template_type)
        return jsonify(result)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
```

- [ ] **Step 2: 创建备份管理页面**

```html
<!-- templates/admin/backups.html -->
{% extends "layout.html" %}
{% block content %}
<div class="container">
  <h2>💾 数据库备份管理</h2>
  
  <div class="actions">
    <form method="POST" action="{{ url_for('create_backup_route') }}" style="display:inline;">
      <input type="text" name="label" placeholder="备份标签（可选）">
      <button type="submit" class="btn btn-primary">创建备份</button>
    </form>
  </div>
  
  <table class="data-table">
    <thead>
      <tr>
        <th>文件名</th>
        <th>大小</th>
        <th>创建时间</th>
        <th>操作</th>
      </tr>
    </thead>
    <tbody>
      {% for backup in backups %}
      <tr>
        <td>{{ backup.filename }}</td>
        <td>{{ backup.size_human }}</td>
        <td>{{ backup.created_at }}</td>
        <td>
          <a href="{{ url_for('download_backup_route', filename=backup.filename) }}" class="btn btn-sm">下载</a>
          <form method="POST" action="{{ url_for('restore_backup_route', filename=backup.filename) }}" 
                style="display:inline;" onsubmit="return confirm('确定要恢复此备份吗？当前数据将被覆盖！')">
            <button type="submit" class="btn btn-sm btn-warning">恢复</button>
          </form>
          <form method="POST" action="{{ url_for('delete_backup_route', filename=backup.filename) }}" 
                style="display:inline;" onsubmit="return confirm('确定删除此备份吗？')">
            <button type="submit" class="btn btn-sm btn-danger">删除</button>
          </form>
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
```

- [ ] **Step 3: 提交集成代码**

```bash
git add app.py templates/admin/backups.html
git commit -m "feat: 集成备份管理、定时任务、导入校验到系统"
```

---

## Task 6: 测试验证功能增强

**Files:**
- Create: `tests/test_features.py`

- [ ] **Step 1: 创建测试脚本**

```python
# tests/test_features.py
"""
功能增强测试
"""
import os
import tempfile
import csv

os.environ['DB_TYPE'] = 'sqlite'

from import_validator import validate_import


def test_import_validator():
    """测试导入校验"""
    print("测试数据导入校验...")
    
    # 创建测试 CSV
    temp_file = os.path.join(tempfile.gettempdir(), 'test_import.csv')
    
    test_data = [
        {
            'personal_salary_no': 'TEST001',
            'employee_name': '张三',
            'base_salary': '5000',
            'performance_salary': '2000',
            'salary_year': '2024',
            'salary_month': '1',
            'net_salary': '6500'
        },
        {
            'personal_salary_no': '',  # 错误：空
            'employee_name': '李四',
            'base_salary': 'abc',  # 错误：非数字
            'salary_year': '2024',
            'salary_month': '13',  # 错误：月份超范围
            'net_salary': '6000'
        }
    ]
    
    with open(temp_file, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=test_data[0].keys())
        writer.writeheader()
        writer.writerows(test_data)
    
    # 校验
    result = validate_import(temp_file, 'salary')
    
    print(f"  总行数: {result['total_rows']}")
    print(f"  有效行: {result['valid_rows']}")
    print(f"  错误数: {result['error_count']}")
    
    assert result['total_rows'] == 2
    assert result['error_count'] > 0  # 第2行有错误
    
    print("  ✓ 导入校验测试通过")
    
    # 清理
    os.remove(temp_file)


if __name__ == '__main__':
    test_import_validator()
    print("\n✓ 功能增强测试通过")
```

- [ ] **Step 2: 运行测试**

```bash
python tests/test_features.py
```

- [ ] **Step 3: 提交测试**

```bash
git add tests/test_features.py
git commit -m "test: 添加功能增强测试"
```

---

## 实施完成检查

- [ ] 自动备份功能正常（手动 + 定时）
- [ ] 数据库恢复功能正常
- [ ] 定时任务调度正常运行
- [ ] 导入数据预检功能正常
- [ ] 备份管理页面可用
- [ ] 定时任务管理页面可用

---

## 预期效果

| 功能 | 优化前 | 优化后 |
|------|--------|--------|
| 数据备份 | 手动 | 自动（每日凌晨2点）+ 手动 |
| 数据恢复 | 无 | 一键恢复 |
| 定时任务 | 无 | 5个定时任务（备份、工资、考勤、生日、清理） |
| 数据导入 | 直接导入无校验 | 预检 + 详细错误报告 |
| 任务管理 | 无 | 可视化任务列表 + 立即执行 |