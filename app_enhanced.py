"""
增强应用模块 - 在原app.py基础上添加所有新功能路由
此模块应在app.py的app创建之后导入
"""
import os
import io
import json
import zipfile
import csv
import logging
from datetime import datetime, timedelta
from io import StringIO, BytesIO
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, jsonify, send_file, abort
from werkzeug.security import generate_password_hash, check_password_hash

import models
import security
from security import (csrf, login_throttle, LoginLogger, OperationLogger,
                      log_operation, performance_monitor, check_password_strength)
from utils import (ExcelHandler, AttachmentHandler, MessageCenter, BackupManager,
                   GlobalSearch, AIAssistant, scheduler, init_scheduler,
                   init_scheduler as init_scheduler_func, clear_cache)


def register_enhanced_routes(app, login_required, admin_required, current_user, is_admin):
    """注册所有增强功能路由"""

    # ================ 全局搜索 ================
    @app.route('/api/search')
    @login_required
    def api_global_search():
        keyword = request.args.get('q', '').strip()
        if not keyword:
            return jsonify({'results': []})
        results = GlobalSearch.search(keyword)
        return jsonify({'results': results, 'count': len(results)})

    @app.route('/search')
    @login_required
    def search_results():
        keyword = request.args.get('q', '').strip()
        results = GlobalSearch.search(keyword) if keyword else []
        return render_template('search_results.html', keyword=keyword, results=results)

    # ================ 通知公告 ================
    @app.route('/announcement/list')
    @login_required
    def announcement_list():
        conn = models.get_conn()
        rows = conn.execute('''
            SELECT * FROM announcements WHERE status='published'
            ORDER BY is_pinned DESC, published_at DESC LIMIT 50
        ''').fetchall()
        conn.close()
        return render_template('announcement_list.html', announcements=rows)

    @app.route('/announcement/add', methods=['GET', 'POST'])
    @admin_required
    def announcement_add():
        if request.method == 'POST':
            conn = models.get_conn()
            conn.execute('''
                INSERT INTO announcements
                (title, content, category, priority, is_pinned, published_by, published_at, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                request.form.get('title'),
                request.form.get('content'),
                request.form.get('category', '通知'),
                request.form.get('priority', '普通'),
                1 if request.form.get('is_pinned') else 0,
                session.get('user_id'),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'published'
            ))
            conn.commit()
            conn.close()
            flash('公告发布成功', 'success')
            return redirect(url_for('announcement_list'))
        return render_template('announcement_form.html')

    @app.route('/announcement/<int:aid>')
    @login_required
    def announcement_detail(aid):
        conn = models.get_conn()
        row = conn.execute('SELECT * FROM announcements WHERE id=?', (aid,)).fetchone()
        if row and session.get('user_id'):
            try:
                conn.execute('''
                    INSERT OR IGNORE INTO announcement_reads (announcement_id, user_id, read_at)
                    VALUES (?, ?, ?)
                ''', (aid, session.get('user_id'), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                conn.commit()
            except Exception:
                pass
        conn.close()
        if not row:
            abort(404)
        return render_template('announcement_detail.html', announcement=row)

    # ================ 消息中心 ================
    @app.route('/api/message/unread_count')
    @login_required
    def api_unread_count():
        user_id = session.get('user_id')
        count = MessageCenter.unread_count(user_id)
        return jsonify({'unread': count})

    @app.route('/api/message/send', methods=['POST'])
    @admin_required
    def api_send_message():
        data = request.get_json() or request.form
        title = data.get('title')
        content = data.get('content')
        target = data.get('target', 'all')
        msg_type = data.get('msg_type', 'system')
        count = MessageCenter.broadcast(title, content, msg_type, target)
        return jsonify({'success': True, 'count': count})

    @app.route('/api/message/mark_read/<int:msg_id>', methods=['POST'])
    @login_required
    def api_mark_read(msg_id):
        MessageCenter.mark_read(msg_id, session.get('user_id'))
        return jsonify({'success': True})

    # ================ 附件上传 ================
    @app.route('/api/upload', methods=['POST'])
    @login_required
    def api_upload():
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '没有文件'}), 400
        file = request.files['file']
        related_type = request.form.get('related_type')
        try:
            related_id = int(request.form.get('related_id', 0))
        except (ValueError, TypeError):
            related_id = 0
        subdir = request.form.get('subdir', 'general')
        result = AttachmentHandler.save(file, related_type, related_id, subdir)
        return jsonify(result)

    @app.route('/attachment/<int:file_id>')
    @login_required
    def attachment_download(file_id):
        att = AttachmentHandler.get(file_id)
        if not att or not os.path.exists(att['file_path']):
            abort(404)
        return send_file(att['file_path'], as_attachment=True, download_name=att['original_name'])

    @app.route('/api/attachment/<int:file_id>', methods=['DELETE'])
    @login_required
    def api_attachment_delete(file_id):
        success = AttachmentHandler.delete(file_id, session.get('user_id'))
        return jsonify({'success': success})

    @app.route('/api/attachments')
    @login_required
    def api_attachments_list():
        related_type = request.args.get('related_type')
        try:
            related_id = int(request.args.get('related_id', 0))
        except (ValueError, TypeError):
            related_id = 0
        if not related_type:
            return jsonify({'items': []})
        items = AttachmentHandler.list_by_related(related_type, related_id)
        return jsonify({'items': [dict(it) for it in items]})

    # ================ 数据备份与恢复 ================
    @app.route('/admin/backup')
    @admin_required
    def admin_backup():
        backups = BackupManager.list_backups()
        return render_template('admin_backup.html', backups=backups)

    @app.route('/api/backup/create', methods=['POST'])
    @admin_required
    def api_backup_create():
        data = request.get_json() or request.form
        name = data.get('name')
        result = BackupManager.create_backup(name=name, user_id=session.get('user_id'))
        return jsonify(result)

    @app.route('/api/backup/<int:bid>/download')
    @admin_required
    def api_backup_download(bid):
        return BackupManager.download_backup(bid) or abort(404)

    @app.route('/api/backup/<int:bid>', methods=['DELETE'])
    @admin_required
    def api_backup_delete(bid):
        success = BackupManager.delete_backup(bid)
        return jsonify({'success': success})

    @app.route('/api/backup/<int:bid>/restore', methods=['POST'])
    @admin_required
    def api_backup_restore(bid):
        success = BackupManager.restore_backup(bid)
        return jsonify({'success': success})

    # ================ 操作日志 ================
    @app.route('/admin/logs/operation')
    @admin_required
    def admin_operation_logs():
        page = int(request.args.get('page', 1))
        username = request.args.get('username', '').strip()
        module = request.args.get('module', '').strip()
        start = request.args.get('start', '').strip()
        end = request.args.get('end', '').strip()

        conditions = []
        params = []
        if username:
            conditions.append('username LIKE ?')
            params.append(f'%{username}%')
        if module:
            conditions.append('module = ?')
            params.append(module)
        if start:
            conditions.append('created_at >= ?')
            params.append(start)
        if end:
            conditions.append('created_at <= ?')
            params.append(end)
        where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''

        conn = models.get_conn()
        total = conn.execute(f'SELECT COUNT(*) as c FROM operation_logs {where}', params).fetchone()['c']
        offset = (page - 1) * 30
        rows = conn.execute(f'''
            SELECT * FROM operation_logs {where}
            ORDER BY created_at DESC LIMIT 30 OFFSET ?
        ''', params + [offset]).fetchall()
        conn.close()
        return render_template('admin_operation_logs.html',
                               logs=rows, total=total, page=page,
                               username=username, module=module, start=start, end=end)

    # ================ 登录日志 ================
    @app.route('/admin/logs/login')
    @admin_required
    def admin_login_logs():
        status = request.args.get('status', '').strip() or None
        username = request.args.get('username', '').strip() or None
        rows = LoginLogger.get_recent(limit=200, status=status, username=username)
        return render_template('admin_login_logs.html', logs=rows,
                               status=status, username=username)

    # ================ AI 智能助手 ================
    @app.route('/api/ai/ask', methods=['POST'])
    @login_required
    def api_ai_ask():
        data = request.get_json() or request.form
        question = data.get('question', '').strip()
        result = AIAssistant.ask(question)
        return jsonify(result)

    @app.route('/ai/assistant')
    @login_required
    def ai_assistant_page():
        return render_template('ai_assistant.html')

    @app.route('/api/ai/suggestions')
    @login_required
    def api_ai_suggestions():
        user_id = session.get('user_id')
        suggestions = AIAssistant.suggest_approvals(user_id)
        anomalies = AIAssistant.detect_anomalies() if is_admin() else []
        return jsonify({'suggestions': suggestions, 'anomalies': anomalies})

    # ================ 主题切换 ================
    @app.route('/api/theme', methods=['POST'])
    @login_required
    def api_theme_switch():
        theme = (request.get_json() or request.form).get('theme', 'light')
        if theme not in ('light', 'dark'):
            theme = 'light'
        session['theme'] = theme
        return jsonify({'success': True, 'theme': theme})

    # ================ 数据可视化大屏 ================
    @app.route('/admin/dashboard_big')
    @admin_required
    def admin_dashboard_big():
        """大数据可视化大屏"""
        return render_template('admin_dashboard_big.html')

    @app.route('/api/dashboard/big_data')
    @admin_required
    def api_dashboard_big_data():
        """大屏数据API"""
        conn = models.get_conn()
        data = {
            'total_employees': 0,
            'departments': [],
            'monthly_salary': [],
            'attendance_today': 0,
            'pending_approvals': 0,
            'devices_running': 0
        }
        try:
            data['total_employees'] = conn.execute('SELECT COUNT(*) as c FROM employees').fetchone()['c']
        except Exception:
            pass
        try:
            data['departments'] = [dict(r) for r in conn.execute('''
                SELECT department as name, COUNT(*) as count FROM employees
                WHERE department IS NOT NULL GROUP BY department
            ''').fetchall()]
        except Exception:
            pass
        try:
            data['monthly_salary'] = [dict(r) for r in conn.execute('''
                SELECT salary_year || '-' || printf('%02d', salary_month) as month,
                       SUM(total_salary) as total, AVG(total_salary) as avg
                FROM salary_info GROUP BY salary_year, salary_month
                ORDER BY salary_year DESC, salary_month DESC LIMIT 12
            ''').fetchall()]
        except Exception:
            pass
        conn.close()
        return jsonify(data)

    # ================ 性能监控面板 ================
    @app.route('/admin/performance')
    @admin_required
    def admin_performance():
        """性能监控"""
        conn = models.get_conn()
        # 慢请求
        slow = conn.execute('''
            SELECT path, method, status_code, duration_ms, created_at
            FROM performance_logs ORDER BY created_at DESC LIMIT 100
        ''').fetchall()
        # 统计
        stats = conn.execute('''
            SELECT
                COUNT(*) as total,
                AVG(duration_ms) as avg_time,
                MAX(duration_ms) as max_time
            FROM performance_logs
            WHERE created_at >= ?
        ''', ((datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),)).fetchone()
        conn.close()
        return render_template('admin_performance.html', slow=slow, stats=stats)

    # ================ 全局错误处理 ================
    @app.errorhandler(404)
    def page_not_found(e):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Not found', 'code': 404}), 404
        return render_template('error.html', code=404, message='页面不存在'), 404

    @app.errorhandler(500)
    def internal_error(e):
        try:
            logging.exception("Internal error")
            conn = models.get_conn()
            conn.execute('''
                INSERT INTO error_logs
                (error_type, error_message, traceback, path, method, user_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                'InternalServerError', str(e)[:500],
                ''.join(traceback.format_exc().splitlines()[-20:]) if 'traceback' in dir() else '',
                request.path, request.method, session.get('user_id'),
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            conn.close()
        except Exception:
            pass
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error', 'code': 500}), 500
        return render_template('error.html', code=500, message='服务器内部错误'), 500

    # ================ API 健康检查 ================
    @app.route('/api/health')
    def api_health():
        return jsonify({
            'status': 'ok',
            'version': '2.0.0',
            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })

    # ================ 数据导出通用接口 ================
    @app.route('/api/export/<table>')
    @login_required
    def api_export_table(table):
        """通用数据导出"""
        # 白名单防止SQL注入
        allowed_tables = {
            'salary_info': 'salary_info',
            'employees': 'employees',
            'attendance_records': 'attendance_records',
            'leave_requests': 'leave_requests',
            'reimbursement_requests': 'reimbursement_requests',
            'performance_records': 'performance_records',
        }
        table_name = allowed_tables.get(table)
        if not table_name:
            return jsonify({'error': '不允许导出的表'}), 400

        # 权限控制
        user = current_user()
        conn = models.get_conn()
        # 员工只能导出自己的数据
        if not is_admin() and table_name in ('salary_info', 'attendance_records',
                                              'leave_requests', 'reimbursement_requests',
                                              'performance_records'):
            try:
                if table_name == 'salary_info':
                    rows = conn.execute('SELECT * FROM salary_info WHERE personal_salary_no=?', (user['personal_salary_no'],)).fetchall()
                else:
                    # 其他表 employee_no 字段
                    rows = conn.execute(f'SELECT * FROM {table_name} WHERE employee_no=?', (user['personal_salary_no'],)).fetchall()
            except Exception:
                rows = []
        else:
            try:
                rows = conn.execute(f'SELECT * FROM {table_name} LIMIT 10000').fetchall()
            except Exception:
                rows = []
        conn.close()

        if not rows:
            return jsonify({'error': '无数据'}), 404

        # 转换为dict
        data = [dict(r) for r in rows]
        headers = [{'key': k, 'label': k, 'width': 15} for k in (data[0].keys() if data else [])]

        try:
            return ExcelHandler.export_data(
                data, headers,
                filename=f'{table}_{datetime.now().strftime("%Y%m%d")}.xlsx',
                sheet_name=table
            )
        except Exception as e:
            return jsonify({'error': str(e)}), 500


# 需要引入traceback模块
import traceback


def setup_enhanced_app(app):
    """初始化增强应用"""
    # 初始化安全模块
    csrf.init_app(app)
    performance_monitor.init_app(app)

    # 配置日志
    log_file = os.path.join(os.path.dirname(__file__), 'logs', 'app.log')
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s')
    handler.setFormatter(formatter)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)

    # 初始化定时任务
    try:
        init_scheduler()
    except Exception as e:
        app.logger.error(f'Scheduler init failed: {e}')

    # 自动备份（启动时）
    try:
        BackupManager.create_backup(name='auto_startup', backup_type='auto')
    except Exception as e:
        app.logger.error(f'Startup backup failed: {e}')
