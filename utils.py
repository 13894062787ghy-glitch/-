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

try:
    from file_validator import FileValidator, create_validator
    from audit import AuditLog
    HAS_FILE_VALIDATOR = True
except ImportError:
    HAS_FILE_VALIDATOR = False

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

        filename = file_storage.filename
        original_name = filename
        ip = request.remote_addr if request else '0.0.0.0'
        username = session.get('username')

        if HAS_FILE_VALIDATOR:
            try:
                validator = create_validator(['image', 'document', 'data', 'archive'], max_size=cls.MAX_SIZE)
                result = validator.validate_file(file_storage, filename)
                ext = '.' + result['ext']
                size = result['size']
                temp_path = result['temp_path']

                safe_name = f"{uuid.uuid4().hex}{ext}"
                date_dir = datetime.now().strftime('%Y%m')
                target_dir = os.path.join(UPLOAD_DIR, subdir, date_dir)
                os.makedirs(target_dir, exist_ok=True)
                file_path = os.path.join(target_dir, safe_name)

                import shutil as _shutil
                _shutil.move(temp_path, file_path)
            except Exception as e:
                if HAS_FILE_VALIDATOR:
                    AuditLog.file_upload_blocked(username, ip, filename, str(e))
                return {'success': False, 'error': str(getattr(e, 'description', str(e)))}
        else:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in cls.ALLOWED_EXT:
                return {'success': False, 'error': f'不允许的文件类型: {ext}'}

            file_storage.seek(0, os.SEEK_END)
            size = file_storage.tell()
            file_storage.seek(0)
            if size > cls.MAX_SIZE:
                return {'success': False, 'error': f'文件过大，最大允许 {cls.MAX_SIZE // 1024 // 1024}MB'}

            safe_name = f"{uuid.uuid4().hex}{ext}"
            date_dir = datetime.now().strftime('%Y%m')
            target_dir = os.path.join(UPLOAD_DIR, subdir, date_dir)
            os.makedirs(target_dir, exist_ok=True)
            file_path = os.path.join(target_dir, safe_name)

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


# ================ 定时任务函数（由 scheduler.py 的 APScheduler 统一调度） ================
# 以下任务函数供 scheduler.py 导入使用，不再使用手写调度器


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


# ================ AI 智能助手 ================
class AIAssistant:
    """AI智能助手 - 简单规则引擎"""

    KEYWORDS = {
        '请假': {
            'response': '📋 **请假申请指引**\n\n您可以通过以下方式提交请假申请：\n\n1. 点击左侧导航栏【我的工作台】→【请假申请】\n2. 或直接点击下方按钮快速前往\n\n请假类型支持：年假、病假、事假、婚假、产假、陪产假、丧假等。\n\n提交后将自动流转至您的直属上级审批。',
            'module': 'leave',
            'action': 'leave/add'
        },
        '工资': {
            'response': '💰 **工资条查询指引**\n\n您可以通过以下方式查看工资明细：\n\n1. 点击左侧导航栏【薪资管理】→【工资条】\n2. 选择需要查询的月份即可查看详细工资明细\n\n工资明细包含：基本工资、绩效奖金、加班费、补贴、社保公积金、个税等项目。\n\n如有疑问请联系人力资源部。',
            'module': 'salary',
            'action': 'employee/salary_detail'
        },
        '薪资': {
            'response': '💰 **薪资管理指引**\n\n薪资管理模块包含以下功能：\n\n• 工资条查询 - 查看每月工资明细\n• 薪资调整记录 - 查看历史调薪记录\n• 个税计算器 - 计算个人所得税\n\n如需查看您的工资条，请点击下方按钮快速前往。',
            'module': 'salary',
            'action': 'employee/salary_detail'
        },
        '考勤': {
            'response': '📊 **考勤查询指引**\n\n您可以通过以下方式查看考勤记录：\n\n1. 点击左侧导航栏【考勤管理】→【考勤统计】\n2. 支持按日、周、月查看考勤明细\n\n考勤记录包含：上班打卡、下班打卡、加班时长、迟到早退、旷工等统计。\n\n如有考勤异常请及时提交补卡申请。',
            'module': 'attendance',
            'action': 'employee/attendance_stats'
        },
        '打卡': {
            'response': '⏰ **打卡指引**\n\n考勤打卡说明：\n\n• 上班打卡时间：每日 09:00 前\n• 下班打卡时间：每日 18:00 后\n• 迟到/早退：超出/提前 30分钟以内\n• 旷工：超出/提前 30分钟以上\n\n查看详细考勤记录请点击下方按钮。',
            'module': 'attendance',
            'action': 'employee/attendance_stats'
        },
        '报销': {
            'response': '💳 **费用报销指引**\n\n您可以通过以下方式提交报销申请：\n\n1. 点击左侧导航栏【我的工作台】→【费用报销】\n2. 填写报销事由、金额，上传相关凭证\n3. 提交后由财务部门审核\n\n报销类型支持：差旅费、办公费、招待费、交通费、培训费等。\n\n报销审批通过后将在次月工资中发放。',
            'module': 'reimbursement',
            'action': 'employee/reimbursement_form'
        },
        '费用': {
            'response': '💳 **费用报销指引**\n\n费用报销流程：\n\n1. 填写报销单 → 2. 上传凭证 → 3. 提交审批 → 4. 财务审核 → 5. 打款\n\n常用报销类型：\n• 差旅费 - 出差相关的交通、住宿、餐饮\n• 办公费 - 办公用品采购\n• 招待费 - 商务招待费用\n• 培训费 - 培训学习费用\n\n立即提交报销请点击下方按钮。',
            'module': 'reimbursement',
            'action': 'employee/reimbursement_form'
        },
        '密码': {
            'response': '🔐 **修改密码指引**\n\n为保障您的账户安全，建议定期修改密码：\n\n1. 点击左侧导航栏【我的工作台】→【密码修改】\n2. 输入原密码和新密码\n3. 点击确认修改即可\n\n密码安全建议：\n• 长度不少于8位\n• 包含大小写字母、数字和特殊字符\n• 不要使用生日、手机号等容易猜测的信息\n• 定期更换密码',
            'module': 'profile',
            'action': 'employee/password_change'
        },
        '审批': {
            'response': '✅ **审批中心指引**\n\n审批中心包含以下功能：\n\n• 待我审批 - 需要您处理的审批事项\n• 我发起的 - 您提交的所有审批申请\n• 我已审批 - 您已处理的审批记录\n• 抄送我的 - 抄送给您的审批事项\n\n各类审批流程：请假、报销、采购、合同、用章等。\n\n立即前往审批中心请点击下方按钮。',
            'module': 'approval',
            'action': 'approval/list'
        },
        '采购': {
            'response': '🛒 **采购管理指引**\n\n采购供应模块包含以下功能：\n\n• 采购申请 - 提交采购需求\n• 采购订单 - 管理采购订单\n• 供应商管理 - 维护供应商信息\n• 合同管理 - 采购合同管理\n• 入库管理 - 采购物资入库\n\n如有采购需求请先提交采购申请，经审批通过后方可采购。',
            'module': 'procurement',
            'action': 'procurement/contract_list'
        },
        '设备': {
            'response': '🔧 **设备资产管理指引**\n\n设备资产管理模块包含以下功能：\n\n• 设备档案 - 查看所有设备信息\n• 设备领用 - 申请领用设备\n• 设备归还 - 归还已领用设备\n• 设备维修 - 提交维修申请\n• 设备报废 - 设备报废处理\n\n如需领用设备或查看设备清单，请点击下方按钮。',
            'module': 'device',
            'action': 'device/info_list'
        },
        '资产': {
            'response': '🏢 **资产管理指引**\n\n资产管理模块包含：\n\n• 固定资产管理 - 固定资产登记、折旧、盘点\n• 设备管理 - 办公设备领用、维修、报废\n• 耗材管理 - 办公用品库存管理\n\n查看您名下的资产请点击下方按钮。',
            'module': 'device',
            'action': 'device/info_list'
        },
        '培训': {
            'response': '📚 **培训课程指引**\n\n培训发展模块包含以下功能：\n\n• 培训课程 - 查看可报名的培训课程\n• 我的培训 - 查看已报名/已完成的培训\n• 培训计划 - 年度培训计划\n• 考试管理 - 在线考试及证书\n\n持续学习提升自我，快来看看有哪些精彩课程吧！',
            'module': 'training',
            'action': 'employee/training_courses'
        },
        '员工': {
            'response': '👥 **员工信息指引**\n\n您可以通过以下方式查看和管理员工信息：\n\n• 员工档案 - 查看员工基本信息\n• 组织架构 - 查看公司组织架构\n• 入职管理 - 新员工入职流程\n• 离职管理 - 员工离职流程\n\n如需查看员工信息，请点击下方按钮。',
            'module': 'employee',
            'action': 'employee/list'
        },
        '人事': {
            'response': '👥 **人事管理指引**\n\n人事管理模块包含：\n\n• 员工档案 - 员工基本信息管理\n• 组织架构 - 部门和岗位管理\n• 入职/离职 - 员工入离职流程\n• 合同管理 - 劳动合同管理\n• 奖惩管理 - 员工奖惩记录\n\n查看员工列表请点击下方按钮。',
            'module': 'employee',
            'action': 'employee/list'
        },
        '部门': {
            'response': '🏢 **部门管理指引**\n\n组织架构与部门管理：\n\n公司下设多个部门，包括：\n• 行政人事部 - 行政、人事、招聘\n• 财务部 - 财务、会计、出纳\n• 技术部 - 研发、测试、运维\n• 市场部 - 市场、销售、客服\n• 运营部 - 产品、运营、设计\n\n查看完整组织架构请前往员工列表。',
            'module': 'employee',
            'action': 'employee/list'
        },
        '合同': {
            'response': '📄 **合同管理指引**\n\n合同管理模块包含：\n\n• 劳动合同 - 员工劳动合同管理\n• 采购合同 - 供应商采购合同\n• 销售合同 - 客户销售合同\n• 其他合同 - 其他类型合同\n\n合同管理支持：新建、审批、归档、查询、到期提醒等功能。',
            'module': 'contract',
            'action': 'procurement/contract_list'
        },
        '绩效': {
            'response': '📈 **绩效管理指引**\n\n绩效管理模块包含：\n\n• 绩效考核 - 月度/季度/年度考核\n• 绩效目标 - 目标制定与追踪\n• 绩效面谈 - 面谈记录管理\n• 绩效申诉 - 绩效申诉处理\n\n绩效考核结果将影响薪资调整和晋升机会。',
            'module': 'performance',
            'action': 'employee/attendance_stats'
        },
        '福利': {
            'response': '🎁 **员工福利指引**\n\n公司为员工提供以下福利：\n\n• 五险一金 - 养老、医疗、失业、工伤、生育、住房公积金\n• 带薪年假 - 根据工龄5-15天不等\n• 节日福利 - 春节、中秋等节日礼品\n• 年度体检 - 每年一次免费体检\n• 团建活动 - 定期团建和部门活动\n\n更多福利详情请咨询人力资源部。',
            'module': 'welfare',
            'action': 'employee/list'
        },
        '招聘': {
            'response': '🎯 **招聘管理指引**\n\n招聘管理模块包含：\n\n• 职位管理 - 发布和管理招聘职位\n• 简历管理 - 收集和筛选简历\n• 面试管理 - 安排面试和记录\n• offer管理 - 发放录用通知\n\n如有招聘需求，请联系人力资源部。',
            'module': 'recruitment',
            'action': 'employee/list'
        },
        '系统': {
            'response': '⚙️ **系统设置指引**\n\n系统管理功能（仅管理员可见）：\n\n• 用户管理 - 系统用户账号管理\n• 角色权限 - 角色和权限配置\n• 菜单管理 - 系统菜单配置\n• 数据字典 - 系统数据字典维护\n• 操作日志 - 系统操作日志查询\n• 系统配置 - 系统参数设置\n\n如您需要系统权限调整，请联系管理员。',
            'module': 'system',
            'action': 'system/users'
        },
        '管理员': {
            'response': '👨‍💼 **管理员功能指引**\n\n系统管理员拥有以下权限：\n\n• 用户管理 - 增删改查系统用户\n• 角色权限管理 - 配置角色和权限\n• 组织架构管理 - 管理部门和岗位\n• 系统配置 - 设置系统参数\n• 数据备份 - 数据库备份和恢复\n• 操作日志 - 查看所有操作记录\n\n普通员工如有需求请联系系统管理员。',
            'module': 'system',
            'action': 'system/users'
        },
        '你好': {
            'response': '👋 您好！我是您的智能助手**小智**。\n\n很高兴为您服务！我可以帮您解答以下问题：\n\n• 📋 如何提交请假申请？\n• 💰 如何查看工资条？\n• 📊 考勤记录怎么查？\n• 💳 费用报销流程？\n• 🔐 如何修改密码？\n• ✅ 审批中心在哪里？\n• 🛒 采购流程是怎样的？\n• 🔧 设备管理在哪里？\n• 📚 培训课程怎么查看？\n\n请直接输入您的问题，或点击下方的快捷问题，我会尽力为您解答！',
            'module': None,
            'action': None
        },
        '你是谁': {
            'response': '🤖 我是**智臻智能助手小智**，是基于规则引擎构建的AI助手。\n\n我的职责是帮助您快速熟悉和使用企业管理系统。我可以为您提供：\n\n• 📋 功能操作指引\n• 💡 业务流程说明\n• ⚠️ 异常问题提醒\n• 🔍 系统功能导航\n\n我目前支持的功能模块包括：请假、工资、考勤、报销、审批、采购、设备、培训、人事等。\n\n有什么我可以帮助您的吗？',
            'module': None,
            'action': None
        },
        '谢谢': {
            'response': '😊 不客气！能帮到您是我的荣幸。\n\n如果您还有其他问题，随时可以问我哦~\n\n祝您工作愉快！🎉',
            'module': None,
            'action': None
        },
        '帮助': {
            'response': '🆘 **帮助中心**\n\n我是您的智能助手小智，可以帮您解答各种系统使用问题。\n\n**使用方法：**\n1. 在下方输入框输入您的问题\n2. 或点击快捷问题快速获取答案\n3. 我会根据关键词匹配给出相应的指引\n\n**常见问题分类：**\n• 📋 人事行政 - 请假、考勤、员工信息\n• 💰 薪资福利 - 工资、报销、福利\n• 🔧 资产设备 - 设备、采购、合同\n• 📚 培训发展 - 培训课程、考试\n• ⚙️ 系统设置 - 密码、权限、系统功能\n\n有什么问题尽管问我吧！',
            'module': None,
            'action': None
        },
        '首页': {
            'response': '🏠 **返回首页**\n\n您可以点击左上角的logo或"首页"按钮返回系统首页。\n\n首页仪表盘包含：\n• 📊 数据概览 - 关键指标统计\n• 📋 待办事项 - 需要处理的事项\n• 📅 日程安排 - 今日日程\n• 📈 数据图表 - 业务数据可视化\n\n点击下方按钮返回首页。',
            'module': 'dashboard',
            'action': 'dashboard'
        },
        '退出': {
            'response': '🚪 **退出登录**\n\n如需退出系统，请点击右上角您的头像，选择"退出登录"。\n\n温馨提示：\n• 请确保您的工作已保存\n• 关闭浏览器前建议先退出登录\n• 在公共电脑上务必退出登录\n\n感谢您使用智臻管理系统！',
            'module': None,
            'action': None
        }
    }

    @classmethod
    def ask(cls, question):
        """智能问答"""
        if not question:
            return {'success': False, 'response': '请输入您的问题'}

        question = question.lower().strip()
        question = question.replace('？', '').replace('?', '').replace('！', '').replace('!', '')

        for keyword, info in cls.KEYWORDS.items():
            if keyword in question:
                return {
                    'success': True,
                    'response': info['response'],
                    'module': info.get('module'),
                    'action': info.get('action'),
                    'matched_keyword': keyword
                }

        return {
            'success': True,
            'response': '🤔 抱歉，我暂时还不太理解您的问题。\n\n我目前可以帮您解答以下方面的问题：\n\n• 📋 请假申请\n• 💰 工资查询\n• 📊 考勤记录\n• 💳 费用报销\n• 🔐 修改密码\n• ✅ 审批中心\n• 🛒 采购管理\n• 🔧 设备资产\n• 📚 培训课程\n• 👥 员工人事\n\n请尝试输入更具体的关键词，或点击下方的快捷问题，我会尽力为您解答！',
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
