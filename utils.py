"""
工具函数模块 - 集中提供Excel导入导出、附件上传、消息推送、AI助手等通用功能
"""
import os
import io
import json
import uuid
import shutil
import hashlib
import zipfile
import sqlite3
import threading
import time
import logging
from datetime import datetime, timedelta
from io import BytesIO, StringIO
from functools import wraps
from flask import session, request, current_app, jsonify, send_file, abort
import csv

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

import models

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
BACKUP_DIR = os.path.join(os.path.dirname(__file__), 'backups')
LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')

# 确保目录存在
for d in (UPLOAD_DIR, BACKUP_DIR, LOG_DIR):
    os.makedirs(d, exist_ok=True)


# ================ Excel 导入导出 ================
class ExcelHandler:
    """Excel 处理工具"""

    @staticmethod
    def export_data(data, headers, filename='export.xlsx', sheet_name='Sheet1', title=None):
        """
        导出数据为Excel
        :param data: list of dict 或 list of list
        :param headers: list of dict {'key': 'name', 'label': '姓名', 'width': 20}
        :param filename: 文件名
        :param sheet_name: sheet名称
        :param title: 标题
        """
        if not HAS_OPENPYXL:
            # 降级为CSV
            return ExcelHandler._export_csv(data, headers, filename.replace('.xlsx', '.csv'))

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_name[:31]  # Excel sheet名最长31字符

        # 样式
        header_font = Font(name='微软雅黑', size=11, bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        header_align = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin', color='D0D0D0'),
            right=Side(style='thin', color='D0D0D0'),
            top=Side(style='thin', color='D0D0D0'),
            bottom=Side(style='thin', color='D0D0D0')
        )
        title_font = Font(name='微软雅黑', size=14, bold=True)
        title_align = Alignment(horizontal='center', vertical='center')

        row = 1
        # 标题行
        if title:
            ws.cell(row=row, column=1, value=title)
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=len(headers))
            ws.cell(row=row, column=1).font = title_font
            ws.cell(row=row, column=1).alignment = title_align
            ws.row_dimensions[row].height = 28
            row += 1

        # 表头
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col_idx, value=h.get('label', h.get('key', '')))
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_align
            cell.border = thin_border
            # 设置列宽
            if h.get('width'):
                ws.column_dimensions[get_column_letter(col_idx)].width = h['width']
        row += 1

        # 数据
        for item in data:
            for col_idx, h in enumerate(headers, 1):
                key = h.get('key')
                val = item.get(key) if isinstance(item, dict) else (item[col_idx-1] if col_idx-1 < len(item) else '')
                # 格式化
                if h.get('format') and val is not None:
                    try:
                        val = h['format'](val)
                    except Exception:
                        pass
                cell = ws.cell(row=row, column=col_idx, value=val)
                cell.alignment = Alignment(horizontal=h.get('align', 'left'), vertical='center', wrap_text=True)
                cell.border = thin_border
                if h.get('type') == 'number' and val is not None:
                    cell.number_format = h.get('number_format', '#,##0.00')
            row += 1

        # 冻结表头
        ws.freeze_panes = ws.cell(row=row - len(data) if data else row, column=1)

        # 输出
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=filename
        )

    @staticmethod
    def _export_csv(data, headers, filename):
        """降级CSV导出"""
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow([h.get('label', h.get('key', '')) for h in headers])
        for item in data:
            row = []
            for h in headers:
                key = h.get('key')
                row.append(item.get(key) if isinstance(item, dict) else '')
            writer.writerow(row)
        # BOM以支持中文
        bom_output = BytesIO(b'\xef\xbb\xbf' + output.getvalue().encode('utf-8'))
        return send_file(
            bom_output,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )

    @staticmethod
    def import_data(file_storage, sheet_name=None, start_row=2):
        """
        导入Excel数据
        :param file_storage: request.files 中的文件对象
        :param sheet_name: sheet名称，None表示第一个
        :param start_row: 起始行（默认跳过表头）
        :return: list of dict，第一行作为键
        """
        if not HAS_OPENPYXL:
            return {'success': False, 'error': 'openpyxl 库未安装'}

        try:
            wb = openpyxl.load_workbook(file_storage, data_only=True, read_only=True)
            ws = wb[sheet_name] if sheet_name else wb.active
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                return {'success': False, 'error': '文件为空'}

            # 第一行作为表头
            headers = [str(h or '').strip() for h in rows[0]]
            data = []
            for row in rows[start_row - 1:]:
                if not any(row):
                    continue
                item = {}
                for i, val in enumerate(row):
                    if i < len(headers):
                        # 处理日期
                        if hasattr(val, 'strftime'):
                            val = val.strftime('%Y-%m-%d %H:%M:%S')
                        elif val is None:
                            val = ''
                        item[headers[i]] = val
                if any(str(v).strip() for v in item.values()):
                    data.append(item)
            return {'success': True, 'data': data, 'headers': headers, 'count': len(data)}
        except Exception as e:
            return {'success': False, 'error': str(e)}


# ================ 附件上传 ================
class AttachmentHandler:
    """附件上传管理"""

    ALLOWED_EXT = {'.jpg', '.jpeg', '.png', '.gif', '.pdf', '.doc', '.docx',
                   '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.zip', '.rar',
                   '.mp4', '.mp3'}

    MAX_SIZE = 50 * 1024 * 1024  # 50MB

    @classmethod
    def save(cls, file_storage, related_type=None, related_id=None, subdir='general'):
        """保存上传文件"""
        if not file_storage or not file_storage.filename:
            return {'success': False, 'error': '没有文件'}

        # 验证扩展名
        ext = os.path.splitext(file_storage.filename)[1].lower()
        if ext not in cls.ALLOWED_EXT:
            return {'success': False, 'error': f'不允许的文件类型: {ext}'}

        # 验证大小
        file_storage.seek(0, os.SEEK_END)
        size = file_storage.tell()
        file_storage.seek(0)
        if size > cls.MAX_SIZE:
            return {'success': False, 'error': f'文件过大，最大允许 {cls.MAX_SIZE // 1024 // 1024}MB'}

        # 生成安全的文件名
        original_name = file_storage.filename
        safe_name = f"{uuid.uuid4().hex}{ext}"
        date_dir = datetime.now().strftime('%Y%m')
        target_dir = os.path.join(UPLOAD_DIR, subdir, date_dir)
        os.makedirs(target_dir, exist_ok=True)
        file_path = os.path.join(target_dir, safe_name)

        # 保存文件
        file_storage.save(file_path)

        # 计算MD5用于去重
        md5_hash = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                md5_hash.update(chunk)
        file_md5 = md5_hash.hexdigest()

        # 写入数据库
        try:
            conn = models.get_conn()
            cur = conn.execute('''
                INSERT INTO attachments
                (filename, original_name, file_path, file_size, mime_type, related_type, related_id, uploaded_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                safe_name, original_name, file_path, size,
                file_storage.mimetype, related_type, related_id,
                session.get('user_id'),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            file_id = cur.lastrowid
            conn.commit()
            conn.close()
        except Exception as e:
            os.remove(file_path)
            return {'success': False, 'error': f'保存记录失败: {e}'}

        return {
            'success': True,
            'id': file_id,
            'filename': safe_name,
            'original_name': original_name,
            'file_size': size,
            'file_md5': file_md5,
            'url': f'/attachment/{file_id}'
        }

    @classmethod
    def get(cls, file_id):
        """获取附件"""
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM attachments WHERE id=?', (file_id,)).fetchone()
        conn.close()
        if not row:
            return None
        return dict(row)

    @classmethod
    def delete(cls, file_id, user_id=None):
        """删除附件"""
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM attachments WHERE id=?', (file_id,)).fetchone()
        if not row:
            conn.close()
            return False
        # 权限校验：上传者或管理员
        if user_id and row['uploaded_by'] != user_id:
            # 查询是否管理员
            user = conn.execute('SELECT user_type FROM users WHERE id=?', (user_id,)).fetchone()
            if not user or user['user_type'] != 'admin':
                conn.close()
                return False
        try:
            if os.path.exists(row['file_path']):
                os.remove(row['file_path'])
        except Exception:
            pass
        conn.execute('DELETE FROM attachments WHERE id=?', (file_id,))
        conn.commit()
        conn.close()
        return True

    @classmethod
    def list_by_related(cls, related_type, related_id):
        """查询业务关联的所有附件"""
        conn = models.get_conn()
        rows = conn.execute('''
            SELECT * FROM attachments
            WHERE related_type=? AND related_id=?
            ORDER BY created_at DESC
        ''', (related_type, related_id)).fetchall()
        conn.close()
        return rows


# ================ 消息中心 ================
class MessageCenter:
    """消息中心"""

    @staticmethod
    def send(sender_id, receiver_id, title, content, msg_type='system'):
        """发送消息"""
        conn = models.get_conn()
        conn.execute('''
            INSERT INTO messages (sender_id, receiver_id, title, content, msg_type, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (sender_id, receiver_id, title, content, msg_type,
              datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
        return True

    @staticmethod
    def broadcast(title, content, msg_type='system', target_type='all', target_dept=None):
        """广播消息"""
        conn = models.get_conn()
        if target_type == 'all':
            users = conn.execute("SELECT id FROM users").fetchall()
        elif target_type == 'admin':
            users = conn.execute("SELECT id FROM users WHERE user_type='admin'").fetchall()
        else:
            users = conn.execute("SELECT id FROM users WHERE user_type='employee'").fetchall()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for u in users:
            conn.execute('''
                INSERT INTO messages (sender_id, receiver_id, title, content, msg_type, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (None, u['id'], title, content, msg_type, now))
        conn.commit()
        conn.close()
        return len(users)

    @staticmethod
    def get_inbox(user_id, unread_only=False, limit=50, offset=0):
        """获取收件箱"""
        conn = models.get_conn()
        if unread_only:
            total = conn.execute('SELECT COUNT(*) as c FROM messages WHERE receiver_id=? AND is_read=0', (user_id,)).fetchone()['c']
            rows = conn.execute('''
                SELECT * FROM messages WHERE receiver_id=? AND is_read=0
                ORDER BY created_at DESC LIMIT ? OFFSET ?
            ''', (user_id, limit, offset)).fetchall()
        else:
            total = conn.execute('SELECT COUNT(*) as c FROM messages WHERE receiver_id=?', (user_id,)).fetchone()['c']
            rows = conn.execute('''
                SELECT * FROM messages WHERE receiver_id=?
                ORDER BY created_at DESC LIMIT ? OFFSET ?
            ''', (user_id, limit, offset)).fetchall()
        conn.close()
        return rows, total

    @staticmethod
    def mark_read(msg_id, user_id):
        """标记已读"""
        conn = models.get_conn()
        conn.execute('UPDATE messages SET is_read=1 WHERE id=? AND receiver_id=?', (msg_id, user_id))
        conn.commit()
        conn.close()

    @staticmethod
    def unread_count(user_id):
        """未读消息数"""
        conn = models.get_conn()
        c = conn.execute('SELECT COUNT(*) as c FROM messages WHERE receiver_id=? AND is_read=0', (user_id,)).fetchone()['c']
        conn.close()
        return c


# ================ 数据备份与恢复 ================
class BackupManager:
    """数据库备份管理"""

    @staticmethod
    def create_backup(name=None, backup_type='manual', user_id=None):
        """创建备份"""
        try:
            now = datetime.now()
            if not name:
                name = f"backup_{now.strftime('%Y%m%d_%H%M%S')}.db"
            backup_name = name if name.endswith('.db') else f"{name}.db"
            backup_path = os.path.join(BACKUP_DIR, backup_name)

            # 复制数据库文件
            shutil.copy2(models.DB_PATH, backup_path)
            file_size = os.path.getsize(backup_path)

            # 记录
            conn = models.get_conn()
            conn.execute('''
                INSERT INTO backup_records
                (backup_name, file_path, file_size, backup_type, status, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (backup_name, backup_path, file_size, backup_type, 'success', user_id,
                  now.strftime('%Y-%m-%d %H:%M:%S')))
            conn.commit()
            conn.close()

            return {'success': True, 'name': backup_name, 'path': backup_path, 'size': file_size}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    @staticmethod
    def list_backups():
        """列出所有备份"""
        conn = models.get_conn()
        rows = conn.execute('SELECT * FROM backup_records ORDER BY created_at DESC').fetchall()
        conn.close()
        return rows

    @staticmethod
    def delete_backup(backup_id):
        """删除备份"""
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM backup_records WHERE id=?', (backup_id,)).fetchone()
        if not row:
            conn.close()
            return False
        try:
            if os.path.exists(row['file_path']):
                os.remove(row['file_path'])
        except Exception:
            pass
        conn.execute('DELETE FROM backup_records WHERE id=?', (backup_id,))
        conn.commit()
        conn.close()
        return True

    @staticmethod
    def download_backup(backup_id):
        """下载备份文件"""
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM backup_records WHERE id=?', (backup_id,)).fetchone()
        conn.close()
        if not row or not os.path.exists(row['file_path']):
            return None
        return send_file(row['file_path'], as_attachment=True, download_name=row['backup_name'])

    @staticmethod
    def restore_backup(backup_id):
        """恢复备份（需停止当前连接）"""
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM backup_records WHERE id=?', (backup_id,)).fetchone()
        conn.close()
        if not row or not os.path.exists(row['file_path']):
            return False
        try:
            conn.close()
            # 备份当前数据库
            BackupManager.create_backup(name='auto_before_restore', backup_type='auto')
            # 还原
            shutil.copy2(row['file_path'], models.DB_PATH)
            return True
        except Exception:
            return False


# ================ 定时任务 ================
class Scheduler:
    """轻量级定时任务调度器"""

    def __init__(self):
        self._tasks = []
        self._running = False
        self._thread = None

    def add_task(self, name, func, interval_seconds, run_immediately=False):
        """添加定时任务"""
        self._tasks.append({
            'name': name,
            'func': func,
            'interval': interval_seconds,
            'last_run': 0 if run_immediately else time.time(),
            'enabled': True
        })

    def remove_task(self, name):
        """移除任务"""
        self._tasks = [t for t in self._tasks if t['name'] != name]

    def start(self):
        """启动调度器"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _run(self):
        while self._running:
            now = time.time()
            for task in self._tasks:
                if not task['enabled']:
                    continue
                if now - task['last_run'] >= task['interval']:
                    try:
                        task['func']()
                        task['last_run'] = now
                    except Exception as e:
                        logging.error(f"Task {task['name']} error: {e}")
            time.sleep(10)


scheduler = Scheduler()


def birthday_reminder_task():
    """生日提醒任务"""
    try:
        conn = models.get_conn()
        today = datetime.now().strftime('%m-%d')
        # 假设有员工表，根据生日字段提醒
        try:
            rows = conn.execute('''
                SELECT id, name, birth_date FROM employees
                WHERE substr(birth_date, 6, 5) = ?
            ''', (today,)).fetchall()
            for r in rows:
                # 通知管理员
                admins = conn.execute("SELECT id FROM users WHERE user_type='admin'").fetchall()
                title = f"🎂 员工生日提醒：{r['name']}"
                content = f"今天是员工 {r['name']} 的生日，记得送上祝福哦！"
                for admin in admins:
                    MessageCenter.send(None, admin['id'], title, content, 'reminder')
        except Exception:
            pass
        conn.close()
    except Exception as e:
        logging.error(f"birthday_reminder_task error: {e}")


def work_anniversary_task():
    """入职周年提醒"""
    try:
        conn = models.get_conn()
        today = datetime.now().strftime('%m-%d')
        try:
            rows = conn.execute('''
                SELECT id, name, hire_date FROM employees
                WHERE substr(hire_date, 6, 5) = ?
            ''', (today,)).fetchall()
            for r in rows:
                if r['hire_date']:
                    years = datetime.now().year - int(r['hire_date'][:4])
                    if years >= 1:
                        admins = conn.execute("SELECT id FROM users WHERE user_type='admin'").fetchall()
                        title = f"🎉 员工入职周年：{r['name']}"
                        content = f"今天是 {r['name']} 入职 {years} 周年的日子"
                        for admin in admins:
                            MessageCenter.send(None, admin['id'], title, content, 'reminder')
        except Exception:
            pass
        conn.close()
    except Exception as e:
        logging.error(f"work_anniversary_task error: {e}")


def auto_backup_task():
    """自动备份任务"""
    BackupManager.create_backup(name='auto_daily', backup_type='auto')


def cleanup_logs_task():
    """清理过期日志任务"""
    try:
        conn = models.get_conn()
        # 清理30天前的操作日志
        cutoff = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d %H:%M:%S')
        conn.execute('DELETE FROM operation_logs WHERE created_at < ?', (cutoff,))
        # 清理90天前的登录日志
        cutoff2 = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d %H:%M:%S')
        conn.execute('DELETE FROM login_logs WHERE created_at < ?', (cutoff2,))
        # 清理7天前的性能日志
        cutoff3 = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
        conn.execute('DELETE FROM performance_logs WHERE created_at < ?', (cutoff3,))
        conn.commit()
        conn.close()
    except Exception as e:
        logging.error(f"cleanup_logs_task error: {e}")


def init_scheduler():
    """初始化定时任务"""
    # 每天凌晨2点执行
    scheduler.add_task('birthday_reminder', birthday_reminder_task, 86400)
    scheduler.add_task('work_anniversary', work_anniversary_task, 86400)
    # 每天凌晨3点自动备份
    scheduler.add_task('auto_backup', auto_backup_task, 86400)
    # 每天凌晨4点清理日志
    scheduler.add_task('cleanup_logs', cleanup_logs_task, 86400)
    scheduler.start()


# ================ AI 智能助手 ================
class AIAssistant:
    """AI智能助手 - 简单规则引擎"""

    KEYWORDS = {
        '请假': {
            'response': '您可以通过【我的工作台 → 请假申请】提交请假申请，或直接访问 /leave/add',
            'module': 'leave',
            'action': 'leave/add'
        },
        '工资': {
            'response': '查询工资请进入【薪资管理 → 工资条】或访问 /employee/salary_detail',
            'module': 'salary',
            'action': 'employee/salary_detail'
        },
        '考勤': {
            'response': '查看考勤请进入【考勤管理】或访问 /employee/attendance_stats',
            'module': 'attendance',
            'action': 'employee/attendance_stats'
        },
        '报销': {
            'response': '提交报销请进入【我的工作台 → 费用报销】或访问 /employee/reimbursement_form',
            'module': 'reimbursement',
            'action': 'employee/reimbursement_form'
        },
        '密码': {
            'response': '修改密码请进入【我的工作台 → 密码修改】或访问 /employee/password_change',
            'module': 'profile',
            'action': 'employee/password_change'
        },
        '审批': {
            'response': '审批中心位于导航栏【审批中心】',
            'module': 'approval',
            'action': 'approval/list'
        },
        '采购': {
            'response': '采购管理请进入导航栏【采购供应】',
            'module': 'procurement',
            'action': 'procurement/contract_list'
        },
        '设备': {
            'response': '设备管理请进入导航栏【设备资产】',
            'module': 'device',
            'action': 'device/info_list'
        },
        '培训': {
            'response': '培训课程请进入【我的工作台 → 培训课程】',
            'module': 'training',
            'action': 'employee/training_courses'
        }
    }

    @classmethod
    def ask(cls, question):
        """智能问答"""
        if not question:
            return {'success': False, 'response': '请输入您的问题'}

        question = question.lower().strip()

        # 关键词匹配
        for keyword, info in cls.KEYWORDS.items():
            if keyword in question:
                return {
                    'success': True,
                    'response': info['response'],
                    'module': info['module'],
                    'action': info['action'],
                    'matched_keyword': keyword
                }

        # 默认回复
        return {
            'success': True,
            'response': '我是您的智能助手小智，可以帮您解答关于请假、工资、考勤、报销、审批、采购、设备等问题。\n\n请尝试输入您想了解的功能关键词。',
            'module': None
        }

    @classmethod
    def suggest_approvals(cls, user_id):
        """审批建议（基于规则）"""
        conn = models.get_conn()
        try:
            # 待办审批
            pending = conn.execute('''
                SELECT COUNT(*) as c FROM approvals WHERE approver_id=? AND status='pending'
            ''', (user_id,)).fetchone()['c']
        except Exception:
            pending = 0

        suggestions = []
        if pending > 10:
            suggestions.append(f"您有 {pending} 个待审批，建议优先处理金额较大或加急的申请")
        if pending > 0:
            suggestions.append("审批时可结合申请人历史表现和规则匹配度综合判断")

        conn.close()
        return suggestions

    @classmethod
    def detect_anomalies(cls):
        """异常检测"""
        conn = models.get_conn()
        anomalies = []
        try:
            # 异常考勤
            rows = conn.execute('''
                SELECT employee_no, COUNT(*) as c FROM attendance_records
                WHERE status='异常' GROUP BY employee_no HAVING c > 5
            ''').fetchall()
            for r in rows:
                anomalies.append({
                    'type': 'attendance',
                    'severity': 'warning',
                    'description': f"员工 {r['employee_no']} 异常考勤 {r['c']} 次",
                    'target_id': r['employee_no']
                })
        except Exception:
            pass
        conn.close()
        return anomalies


# ================ 全局搜索 ================
class GlobalSearch:
    """全局搜索引擎"""

    @staticmethod
    def search(keyword, limit=20):
        """全局搜索"""
        if not keyword or len(keyword.strip()) < 2:
            return []

        keyword = f"%{keyword.strip()}%"
        results = []
        conn = models.get_conn()

        # 员工
        try:
            rows = conn.execute('''
                SELECT id, name, employee_no, department FROM employees
                WHERE name LIKE ? OR employee_no LIKE ? LIMIT ?
            ''', (keyword, keyword, limit)).fetchall()
            for r in rows:
                results.append({
                    'type': 'employee',
                    'title': f"{r['name']} ({r['employee_no']})",
                    'subtitle': f"员工 - {r['department'] or '未分配部门'}",
                    'url': f"/employee/info?id={r['id']}",
                    'icon': '👤'
                })
        except Exception:
            pass

        # 工资记录
        try:
            rows = conn.execute('''
                SELECT id, employee_name, salary_year, salary_month FROM salary_info
                WHERE employee_name LIKE ? LIMIT ?
            ''', (keyword, keyword, limit)).fetchall()
            for r in rows:
                results.append({
                    'type': 'salary',
                    'title': f"{r['employee_name']} - {r['salary_year']}/{r['salary_month']:02d}",
                    'subtitle': '工资记录',
                    'url': f"/salary/detail/{r['id']}",
                    'icon': '💰'
                })
        except Exception:
            pass

        # 通知公告
        try:
            rows = conn.execute('''
                SELECT id, title, content FROM announcements
                WHERE title LIKE ? OR content LIKE ? LIMIT ?
            ''', (keyword, keyword, keyword, limit)).fetchall()
            for r in rows:
                results.append({
                    'type': 'announcement',
                    'title': r['title'],
                    'subtitle': (r['content'] or '')[:60],
                    'url': f"/announcement/{r['id']}",
                    'icon': '📢'
                })
        except Exception:
            pass

        conn.close()
        return results[:limit]


# ================ 缓存装饰器 ================
_cache = {}
_cache_lock = threading.Lock()


def cached(key, ttl=300):
    """简易内存缓存装饰器"""
    def decorator(f):
        @wraps(f)
        def wrap(*args, **kwargs):
            cache_key = f"{key}:{hash(str(args) + str(kwargs))}"
            now = time.time()
            with _cache_lock:
                if cache_key in _cache:
                    value, expire = _cache[cache_key]
                    if expire > now:
                        return value
            value = f(*args, **kwargs)
            with _cache_lock:
                _cache[cache_key] = (value, now + ttl)
            return value
        return wrap
    return decorator


def clear_cache(prefix=None):
    """清除缓存"""
    with _cache_lock:
        if prefix:
            keys = [k for k in _cache if k.startswith(prefix)]
            for k in keys:
                del _cache[k]
        else:
            _cache.clear()
