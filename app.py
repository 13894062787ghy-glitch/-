"""
智臻管理平台 - 工资管理 / 设备管理 / 采购供应管理
使用原生 Flask + SQLite，避免依赖编译
"""
import os
import socket
import csv
import json
from datetime import datetime
from io import StringIO
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

# 修复 Windows 主机名含非 ASCII 字符导致的 UnicodeDecodeError
_orig_getfqdn = socket.getfqdn
def _patched_getfqdn(name=''):
    try:
        return _orig_getfqdn(name)
    except UnicodeDecodeError:
        return 'localhost'
socket.getfqdn = _patched_getfqdn
_orig_gethostbyaddr = socket.gethostbyaddr
def _patched_gethostbyaddr(ip):
    try:
        return _orig_gethostbyaddr(ip)
    except UnicodeDecodeError:
        return ('localhost', [], [ip])
socket.gethostbyaddr = _patched_gethostbyaddr

import models as db_model

# 导入工资管理扩展模块
import salary_expansion
# 导入综合扩展功能模块
import extension_module
# 导入安全模块（CSRF/登录限制/操作日志/性能监控）
import security
from security import (csrf as csrf_protect, login_throttle, LoginLogger, OperationLogger,
                      log_operation, performance_monitor, check_password_strength)
# 导入缓存模块
import cache
from cache import cache_get, cache_set, cache_delete, cache_delete_pattern
# 导入审计模块
import audit
from audit import AuditLog
# 导入备份模块
import backup
# 导入导入校验模块
from import_validator import validate_import

app = Flask(__name__)
# 从环境变量读取密钥，默认为随机值（首次运行自动生成）
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', os.urandom(32).hex())
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
# 生产环境应设置为True
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SECURE_COOKIE', 'False').lower() == 'true'
# 从环境变量读取debug模式，默认关闭
app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
app.config['TEMPLATES_AUTO_RELOAD'] = True
# 会话超时时间（秒），默认30分钟
app.config['SESSION_TIMEOUT'] = int(os.environ.get('SESSION_TIMEOUT', 1800))
# 静态资源缓存配置
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 3600  # 静态文件默认缓存1小时


# ================ API 频率限制和 IP 黑名单 ================
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address

    _storage_uri = cache._get_redis().__class__.__name__ if cache.is_redis_available() else "memory://"

    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        storage_uri="memory://",
        default_limits=["200 per minute"],
        strategy="fixed-window",
    )
    HAS_LIMITER = True
except ImportError:
    HAS_LIMITER = False
    limiter = None


_ip_blacklist = set()
_brute_force_counter = {}


def is_ip_blacklisted(ip):
    """检查 IP 是否在黑名单"""
    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            return r.sismember('ip_blacklist', ip)
    return ip in _ip_blacklist


def add_ip_to_blacklist(ip, reason, duration=3600):
    """添加 IP 到黑名单"""
    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            r.sadd('ip_blacklist', ip)
            r.setex(f'blacklist_reason:{ip}', duration,
                    json.dumps({'reason': reason, 'time': datetime.now().isoformat()}))
    else:
        _ip_blacklist.add(ip)

    AuditLog.ip_blocked(ip, reason, duration)


def remove_ip_from_blacklist(ip):
    """从黑名单移除 IP"""
    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            r.srem('ip_blacklist', ip)
            r.delete(f'blacklist_reason:{ip}')
    else:
        _ip_blacklist.discard(ip)


@app.before_request
def check_ip_blacklist():
    """检查 IP 黑名单"""
    ip = request.remote_addr or '0.0.0.0'
    if is_ip_blacklisted(ip):
        AuditLog.security(
            'permission_denied', ip,
            details={'reason': 'IP in blacklist'}
        )
        from flask import abort
        abort(403, "您的 IP 已被封禁，请联系管理员")


def record_login_failure(ip, username):
    """记录登录失败，触发暴力破解检测"""
    key = f"login_fail:{ip}"
    fail_count = 0

    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            fail_count = r.incr(key)
            r.expire(key, 300)
    else:
        if key not in _brute_force_counter:
            _brute_force_counter[key] = {'count': 0, 'time': datetime.now()}
        _brute_force_counter[key]['count'] += 1
        fail_count = _brute_force_counter[key]['count']

    if fail_count >= 5:
        add_ip_to_blacklist(ip, "暴力破解登录", duration=3600)
        AuditLog.brute_force_detected(ip, username, fail_count)
        return True
    return False


def clear_login_failures(ip):
    """清除登录失败记录"""
    key = f"login_fail:{ip}"
    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            r.delete(key)
    else:
        _brute_force_counter.pop(key, None)


@app.after_request
def add_cache_headers(response):
    """为静态资源添加缓存头"""
    if request.path.startswith('/static/'):
        if request.path.endswith(('.css', '.js')):
            response.headers['Cache-Control'] = 'public, max-age=86400'  # 24小时
        elif request.path.endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico')):
            response.headers['Cache-Control'] = 'public, max-age=604800'  # 7天
        else:
            response.headers['Cache-Control'] = 'public, max-age=3600'  # 1小时
    return response


def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrap


def current_user():
    if 'user_id' not in session:
        return None
    # 使用 Flask g 缓存，避免同一请求中重复查询数据库
    if 'current_user' not in g:
        conn = db_model.get_conn()
        try:
            g.current_user = conn.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
        finally:
            conn.close()
    return g.current_user


def check_resource_owner(table, record_id, user):
    """检查用户是否是指定资源的拥有者（防止IDOR越权访问）"""
    if user['user_type'] == 'admin':
        return True  # 管理员可以访问所有资源

    conn = db_model.get_conn()
    try:
        # 根据不同表检查拥有者
        owner_fields = {
            'salary_info': 'personal_salary_no',
            'attendance': 'personal_salary_no',
            'leave_requests': 'personal_salary_no',
            'reimbursements': 'personal_salary_no',
            'performance_appraisals': 'personal_salary_no',
            'performance_objectives': 'personal_salary_no',
            'overtime_records': 'personal_salary_no',
            'training_records': 'personal_salary_no',
            'employees': 'personal_salary_no',
        }

        field = owner_fields.get(table)
        if not field:
            return True  # 未知表，默认允许

        # 防御性校验：表名必须在预定义白名单中
        if table not in owner_fields:
            return False

        # 查询资源
        record = conn.execute(f'SELECT {field} FROM {table} WHERE id=?', (record_id,)).fetchone()
        if not record:
            return False  # 资源不存在

        # 检查用户是否是拥有者
        return str(record[field]) == str(user['personal_salary_no'])
    finally:
        conn.close()


def is_admin():
    user = current_user()
    return user and user['user_type'] == 'admin'


def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        user = current_user()
        if not user or user['user_type'] != 'admin':
            flash('权限不足，只有管理员可以访问', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return wrap


# 初始化工资管理扩展路由
salary_expansion.init_salary_expansion_routes(app, login_required, admin_required)


# ================ 工具函数 ================
def get_form(name, default=''):
    val = request.form.get(name, default)
    return val if val else default


def get_float(name, default=0.0):
    try:
        return float(request.form.get(name, default) or default)
    except (ValueError, TypeError):
        return default


def get_int(name, default=0):
    try:
        return int(float(request.form.get(name, default) or default))
    except (ValueError, TypeError):
        return default


def get_date(name, default=None):
    val = request.form.get(name, '')
    if not val:
        return default
    try:
        return val
    except Exception:
        return default


# ================ 输入验证函数 ================
def validate_required(value, field_name, max_length=200):
    """验证必填字段"""
    if not value or not str(value).strip():
        return False, f'{field_name}不能为空'
    if len(str(value)) > max_length:
        return False, f'{field_name}长度不能超过{max_length}个字符'
    return True, None


def validate_length(value, field_name, min_len=0, max_len=200):
    """验证字段长度"""
    val_len = len(str(value)) if value else 0
    if val_len < min_len:
        return False, f'{field_name}长度不能少于{min_len}个字符'
    if val_len > max_len:
        return False, f'{field_name}长度不能超过{max_len}个字符'
    return True, None


def validate_number(value, field_name, min_val=None, max_val=None):
    """验证数字字段"""
    try:
        num = float(value)
        if min_val is not None and num < min_val:
            return False, f'{field_name}不能小于{min_val}'
        if max_val is not None and num > max_val:
            return False, f'{field_name}不能大于{max_val}'
        return True, None
    except (ValueError, TypeError):
        return False, f'{field_name}必须是有效的数字'


def validate_date(value, field_name):
    """验证日期格式"""
    import re
    if not value:
        return True, None  # 日期可以为空
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', str(value)):
        return False, f'{field_name}格式不正确，请使用YYYY-MM-DD格式'
    return True, None


def validate_phone(value, field_name):
    """验证手机号格式"""
    import re
    if not value:
        return True, None  # 手机号可以为空
    if not re.match(r'^1[3-9]\d{9}$', str(value)):
        return False, f'{field_name}格式不正确'
    return True, None


def validate_email(value, field_name):
    """验证邮箱格式"""
    import re
    if not value:
        return True, None  # 邮箱可以为空
    if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', str(value)):
        return False, f'{field_name}格式不正确'
    return True, None


def sanitize_input(value, max_length=500):
    """清理输入，防止XSS"""
    if not value:
        return ''
    import html
    # 转义HTML特殊字符
    value = html.escape(str(value))
    # 限制长度
    return value[:max_length]


def get_pagination(page, per_page=20):
    try:
        page = int(page)
        per_page = int(per_page)
    except (ValueError, TypeError):
        page = 1
        per_page = 20
    offset = (page - 1) * per_page
    return page, per_page, offset


def make_pagination(total, page, per_page, endpoint, **kwargs):
    total_pages = max(1, (total + per_page - 1) // per_page)
    pages = []
    
    if total_pages <= 10:
        pages = list(range(1, total_pages + 1))
    else:
        if page <= 5:
            pages = list(range(1, 8)) + ['...'] + [total_pages]
        elif page >= total_pages - 4:
            pages = [1] + ['...'] + list(range(total_pages - 6, total_pages + 1))
        else:
            pages = [1] + ['...'] + list(range(page - 2, page + 3)) + ['...'] + [total_pages]
    
    # 构建查询参数字典（排除 page 参数，避免冲突）
    args = {}
    for key, value in kwargs.items():
        if value is not None and value != '' and key != 'page':
            args[key] = value
    
    return {
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': total_pages,
        'has_prev': page > 1,
        'has_next': page < total_pages,
        'prev_page': page - 1,
        'next_page': page + 1,
        'pages': pages,
        'endpoint': endpoint,
        'args': args,
    }


# 初始化综合扩展功能路由
extension_module.init_extension_routes(app, login_required, admin_required, current_user, get_form)

# 注册蓝图模块
from blueprints.auth import auth_bp
from blueprints.admin_bp import admin_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
# salary 蓝图待 salary_expansion 解耦后迁移

# 注册工作流引擎蓝图
from workflow import bp as workflow_bp
app.register_blueprint(workflow_bp)

# 注册报表自定义蓝图
from report import bp as report_bp
app.register_blueprint(report_bp)

# 注册Webhook蓝图
from webhook import bp as webhook_bp
app.register_blueprint(webhook_bp)


# 初始化增强功能模块（CSRF/操作日志/全局搜索/AI/消息/附件/备份等）
import app_enhanced
app_enhanced.setup_enhanced_app(app)
app_enhanced.register_enhanced_routes(app, login_required, admin_required, current_user, is_admin)


# ================ 认证路由已迁移至 blueprints/auth.py ================


# ================ 会话超时检查 ================
@app.before_request
def check_session_timeout():
    """检查会话是否超时"""
    # 允许访问的路径
    allowed_paths = ['login', 'static']
    if request.endpoint in allowed_paths:
        return None
    if request.endpoint and request.endpoint.startswith('static'):
        return None
    
    # 检查是否有登录信息
    if 'user_id' not in session:
        return None
    
    # 检查是否有登录时间记录
    if 'login_time' not in session:
        session.clear()
        flash('会话已过期，请重新登录', 'warning')
        return redirect(url_for('auth.login'))
    
    # 检查是否超时
    try:
        login_time = datetime.fromisoformat(session['login_time'])
        elapsed = (datetime.now() - login_time).total_seconds()
        timeout = app.config.get('SESSION_TIMEOUT', 1800)
        if elapsed > timeout:
            session.clear()
            flash(f'会话已超时（{timeout // 60}分钟无操作），请重新登录', 'warning')
            return redirect(url_for('auth.login'))
        # 更新最后活跃时间（可选，延长会话）
        session['last_active'] = datetime.now().isoformat()
    except (ValueError, TypeError):
        # 无效的时间格式，清除会话
        session.clear()
        flash('会话已过期，请重新登录', 'warning')
        return redirect(url_for('auth.login'))


@app.context_processor
def inject_user():
    user = current_user()
    return {
        'current_user': user,
        'is_admin': is_admin() if user else False,
    }


def _get_admin_dashboard_data():
    """获取管理员仪表盘数据（带缓存）"""
    cache_key = 'dashboard:admin'
    cached_data = cache_get(cache_key)
    if cached_data is not None:
        return (
            cached_data['stats'],
            [dict(r) for r in cached_data['salary_data']],
            [dict(r) for r in cached_data['stock_status']],
            [dict(r) for r in cached_data['department_salary']],
            [dict(r) for r in cached_data['attendance_stats']],
            cached_data['pending_stats'],
        )

    conn = db_model.get_conn()
    try:
        stats = {
            'salary_count': conn.execute('SELECT COUNT(*) FROM salary_info').fetchone()[0],
            'device_count': conn.execute('SELECT COUNT(*) FROM device_info').fetchone()[0],
            'supplier_count': conn.execute('SELECT COUNT(*) FROM suppliers').fetchone()[0],
            'stock_count': conn.execute('SELECT COUNT(*) FROM device_stock').fetchone()[0],
            'purchase_count': conn.execute('SELECT COUNT(*) FROM purchase_plans').fetchone()[0],
            'employee_count': conn.execute('SELECT COUNT(*) FROM employees').fetchone()[0],
            'attendance_count': conn.execute('SELECT COUNT(*) FROM attendance').fetchone()[0],
            'leave_count': conn.execute('SELECT COUNT(*) FROM leave_requests').fetchone()[0],
            'reimbursement_count': conn.execute('SELECT COUNT(*) FROM reimbursements').fetchone()[0],
            'pending_leave': conn.execute('SELECT COUNT(*) FROM leave_requests WHERE status="待审批"').fetchone()[0],
            'pending_reimbursement': conn.execute('SELECT COUNT(*) FROM reimbursements WHERE status="待审批"').fetchone()[0],
            'total_salary_amount': conn.execute('SELECT SUM(net_salary) FROM salary_info').fetchone()[0] or 0,
            'attendance_rate': conn.execute('''
                SELECT ROUND(SUM(CASE WHEN status="正常" THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) 
                FROM attendance 
                WHERE attendance_date >= date('now', '-30 days')
            ''').fetchone()[0] or 0,
        }

        salary_data = [dict(r) for r in conn.execute('''
            SELECT salary_year, salary_month, SUM(net_salary) as total 
            FROM salary_info 
            GROUP BY salary_year, salary_month 
            ORDER BY salary_year DESC, salary_month DESC 
            LIMIT 12
        ''').fetchall()]

        stock_status = [dict(r) for r in conn.execute('''
            SELECT device_status, COUNT(*) as count 
            FROM device_stock 
            GROUP BY device_status
        ''').fetchall()]

        department_salary = [dict(r) for r in conn.execute('''
            SELECT department_name, SUM(net_salary) as total 
            FROM salary_info 
            GROUP BY department_name 
            ORDER BY total DESC
            LIMIT 6
        ''').fetchall()]

        attendance_stats = [dict(r) for r in conn.execute('''
            SELECT status, COUNT(*) as count 
            FROM attendance 
            WHERE attendance_date >= date('now', '-30 days')
            GROUP BY status
        ''').fetchall()]

        pending_stats = {
            'leave': stats['pending_leave'],
            'reimbursement': stats['pending_reimbursement'],
        }

        cache_data = {
            'stats': stats,
            'salary_data': salary_data,
            'stock_status': stock_status,
            'department_salary': department_salary,
            'attendance_stats': attendance_stats,
            'pending_stats': pending_stats,
        }
        cache_set(cache_key, cache_data, ttl=300)

        return stats, salary_data, stock_status, department_salary, attendance_stats, pending_stats
    finally:
        conn.close()


def _get_employee_dashboard_data(username):
    """获取员工仪表盘数据（带缓存）"""
    cache_key = f'dashboard:employee:{username}'
    cached_data = cache_get(cache_key)
    if cached_data is not None:
        return (
            dict(cached_data['emp']) if cached_data['emp'] else None,
            cached_data['my_salary_count'],
            cached_data['my_attendance_count'],
            cached_data['my_leave_count'],
            cached_data['my_performance_count'],
            dict(cached_data['latest_salary']) if cached_data['latest_salary'] else None,
            [dict(r) for r in cached_data['recent_attendance']],
            [dict(r) for r in cached_data['my_leaves']],
            cached_data['attendance_normal'],
            cached_data['attendance_abnormal'],
        )

    conn = db_model.get_conn()
    try:
        emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (username,)).fetchone()
        emp_dict = dict(emp) if emp else None

        my_salary_count = conn.execute('SELECT COUNT(*) FROM salary_info WHERE personal_salary_no LIKE ?', ('%' + username + '%',)).fetchone()[0]
        my_attendance_count = conn.execute('SELECT COUNT(*) FROM attendance WHERE employee_no=?', (username,)).fetchone()[0]
        my_leave_count = conn.execute('SELECT COUNT(*) FROM leave_requests WHERE employee_no=?', (username,)).fetchone()[0]
        my_performance_count = conn.execute('SELECT COUNT(*) FROM performance_objectives WHERE employee_no=?', (username,)).fetchone()[0]

        latest_salary = conn.execute('''
            SELECT * FROM salary_info WHERE personal_salary_no LIKE ? 
            ORDER BY salary_year DESC, salary_month DESC LIMIT 1
        ''', ('%' + username + '%',)).fetchone()
        latest_salary_dict = dict(latest_salary) if latest_salary else None

        recent_attendance = [dict(r) for r in conn.execute('''
            SELECT * FROM attendance WHERE employee_no=? 
            ORDER BY attendance_date DESC LIMIT 10
        ''', (username,)).fetchall()]

        my_leaves = [dict(r) for r in conn.execute('''
            SELECT * FROM leave_requests WHERE employee_no=? 
            ORDER BY created_at DESC LIMIT 5
        ''', (username,)).fetchall()]

        attendance_normal = conn.execute('''
            SELECT COUNT(*) FROM attendance WHERE employee_no=? AND status='正常'
        ''', (username,)).fetchone()[0]
        attendance_abnormal = my_attendance_count - attendance_normal

        cache_data = {
            'emp': emp_dict,
            'my_salary_count': my_salary_count,
            'my_attendance_count': my_attendance_count,
            'my_leave_count': my_leave_count,
            'my_performance_count': my_performance_count,
            'latest_salary': latest_salary_dict,
            'recent_attendance': recent_attendance,
            'my_leaves': my_leaves,
            'attendance_normal': attendance_normal,
            'attendance_abnormal': attendance_abnormal,
        }
        cache_set(cache_key, cache_data, ttl=180)

        return emp_dict, my_salary_count, my_attendance_count, my_leave_count, my_performance_count, latest_salary_dict, recent_attendance, my_leaves, attendance_normal, attendance_abnormal
    finally:
        conn.close()


def invalidate_dashboard_cache(username=None):
    """清除仪表盘缓存"""
    cache_delete('dashboard:admin')
    if username:
        cache_delete(f'dashboard:employee:{username}')
    else:
        cache_delete_pattern('dashboard:employee:*')


@app.route('/')
@login_required
def dashboard():
    user = current_user()
    
    if user['user_type'] == 'admin':
        stats, salary_data, stock_status, department_salary, attendance_stats, pending_stats = _get_admin_dashboard_data()
        return render_template('dashboard.html', stats=stats, salary_data=salary_data, 
                               stock_status=stock_status, department_salary=department_salary,
                               attendance_stats=attendance_stats, pending_stats=pending_stats)
    else:
        emp, my_salary_count, my_attendance_count, my_leave_count, my_performance_count, latest_salary, recent_attendance, my_leaves, attendance_normal, attendance_abnormal = _get_employee_dashboard_data(user['username'])
        return render_template('employee_dashboard.html', 
                               emp=emp,
                               my_salary_count=my_salary_count,
                               my_attendance_count=my_attendance_count,
                               my_leave_count=my_leave_count,
                               my_performance_count=my_performance_count,
                               latest_salary=latest_salary,
                               recent_attendance=recent_attendance,
                               my_leaves=my_leaves,
                               attendance_normal=attendance_normal,
                               attendance_abnormal=attendance_abnormal)


@app.route('/api/dashboard/stats')
@login_required
def api_dashboard_stats():
    """仪表盘数据 API（ECharts 用）"""
    user = current_user()
    
    if user['user_type'] != 'admin':
        return jsonify({'error': '无权限访问'}), 403
    
    cache_key = 'dashboard:api:stats'
    cached_data = cache_get(cache_key)
    if cached_data is not None:
        return jsonify(cached_data)
    
    conn = db_model.get_conn()
    try:
        salary_trend_data = conn.execute('''
            SELECT salary_year, salary_month, 
                   SUM(net_salary) as net_salary, 
                   SUM(total_salary) as base_salary
            FROM salary_info
            GROUP BY salary_year, salary_month
            ORDER BY salary_year DESC, salary_month DESC
            LIMIT 12
        ''').fetchall()
        
        salary_trend = {
            'months': [],
            'net_salary': [],
            'base_salary': []
        }
        for row in reversed(salary_trend_data):
            salary_trend['months'].append(f"{row['salary_year']}-{int(row['salary_month']):02d}")
            salary_trend['net_salary'].append(float(row['net_salary'] or 0))
            salary_trend['base_salary'].append(float(row['base_salary'] or 0))
        
        dept_data = conn.execute('''
            SELECT department_name, SUM(net_salary) as total
            FROM salary_info
            GROUP BY department_name
            ORDER BY total DESC
            LIMIT 10
        ''').fetchall()
        
        dept_salary = [{'name': r['department_name'] or '未知', 'value': float(r['total'] or 0)} 
                       for r in dept_data]
        
        attendance_data = conn.execute('''
            SELECT status, COUNT(*) as count
            FROM attendance
            WHERE attendance_date >= date('now', '-30 days')
            GROUP BY status
        ''').fetchall()
        
        attendance = {
            'labels': [r['status'] or '未知' for r in attendance_data],
            'values': [r['count'] for r in attendance_data]
        }
        
        stock_data = conn.execute('''
            SELECT device_status, COUNT(*) as count
            FROM device_stock
            GROUP BY device_status
        ''').fetchall()
        
        stock = [{'name': r['device_status'] or '未知', 'value': r['count']} 
                 for r in stock_data]
        
        result = {
            'salary_trend': salary_trend,
            'dept_salary': dept_salary,
            'attendance': attendance,
            'stock': stock
        }
        
        cache_set(cache_key, result, ttl=300)
        
        return jsonify(result)
    finally:
        conn.close()


# ================ 工资管理系统 ================
@app.route('/salary')
@login_required
def salary_list():
    user = current_user()
    keyword = request.args.get('q', '').strip()
    page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
    
    conn = db_model.get_conn()
    
    base_query = "FROM salary_info WHERE 1=1"
    params = []
    
    if user['user_type'] != 'admin':
        base_query += " AND personal_salary_no LIKE ?"
        params.append('%' + user['username'] + '%')
    
    if keyword:
        base_query += " AND (employee_name LIKE ? OR employee_no LIKE ?)"
        params.extend(['%' + keyword + '%', '%' + keyword + '%'])
    
    total = conn.execute("SELECT COUNT(*) " + base_query, params).fetchone()[0]
    items = conn.execute(
        "SELECT * " + base_query + " ORDER BY salary_year DESC, salary_month DESC LIMIT ? OFFSET ?",
        params + [per_page, offset]).fetchall()
    conn.close()
    
    pagination = make_pagination(total, page, per_page, 'salary_list', q=keyword)
    return render_template('salary/list.html', items=items, keyword=keyword, pagination=pagination)


@app.route('/salary/add', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_add():
    if request.method == 'POST':
        total = sum([get_float(f) for f in [
            'position_salary', 'seniority_salary', 'fixed_total', 'performance_salary',
            'overtime_salary', 'supplement_deduct', 'one_child_subsidy', 'housing_subsidy']])
        deduct = sum([get_float(f) for f in ['housing_fund', 'endowment_insurance',
                      'unemployment_insurance', 'medical_insurance', 'income_tax']])
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO salary_info (
            personal_salary_no, department_no, department_name, employee_name,
            salary_year, salary_month, position_salary, seniority_salary, fixed_total,
            performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
            housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
            medical_insurance, income_tax, total_salary, net_salary)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('personal_salary_no'), get_form('department_no'), get_form('department_name'),
            get_form('employee_name', '-'), get_int('salary_year'), get_int('salary_month'),
            get_float('position_salary'), get_float('seniority_salary'), get_float('fixed_total'),
            get_float('performance_salary'), get_float('overtime_salary'), get_float('supplement_deduct'),
            get_float('one_child_subsidy'), get_float('housing_subsidy'),
            get_float('housing_fund'), get_float('endowment_insurance'),
            get_float('unemployment_insurance'), get_float('medical_insurance'),
            get_float('income_tax'), total, total - deduct))
        conn.commit()
        conn.close()
        flash('工资记录已添加。', 'success')
        return redirect(url_for('salary.salary_list'))
    return render_template('salary/form.html', item=None, title='新增工资记录', action='add')


@app.route('/salary/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM salary_info WHERE id=?', (id,)).fetchone()
    conn.close()
    if not item:
        flash('记录不存在', 'danger')
        return redirect(url_for('salary.salary_list'))
    if request.method == 'POST':
        total = sum([get_float(f) for f in [
            'position_salary', 'seniority_salary', 'fixed_total', 'performance_salary',
            'overtime_salary', 'supplement_deduct', 'one_child_subsidy', 'housing_subsidy']])
        deduct = sum([get_float(f) for f in ['housing_fund', 'endowment_insurance',
                      'unemployment_insurance', 'medical_insurance', 'income_tax']])
        conn = db_model.get_conn()
        conn.execute('''UPDATE salary_info SET
            personal_salary_no=?, department_no=?, department_name=?, employee_name=?,
            salary_year=?, salary_month=?, position_salary=?, seniority_salary=?, fixed_total=?,
            performance_salary=?, overtime_salary=?, supplement_deduct=?, one_child_subsidy=?,
            housing_subsidy=?, housing_fund=?, endowment_insurance=?, unemployment_insurance=?,
            medical_insurance=?, income_tax=?, total_salary=?, net_salary=? WHERE id=?''', (
            get_form('personal_salary_no'), get_form('department_no'), get_form('department_name'),
            get_form('employee_name'), get_int('salary_year'), get_int('salary_month'),
            get_float('position_salary'), get_float('seniority_salary'), get_float('fixed_total'),
            get_float('performance_salary'), get_float('overtime_salary'), get_float('supplement_deduct'),
            get_float('one_child_subsidy'), get_float('housing_subsidy'),
            get_float('housing_fund'), get_float('endowment_insurance'),
            get_float('unemployment_insurance'), get_float('medical_insurance'),
            get_float('income_tax'), total, total - deduct, id))
        conn.commit()
        conn.close()
        flash('已更新。', 'success')
        return redirect(url_for('salary.salary_list'))
    return render_template('salary/form.html', item=item, title='编辑工资记录', action='edit')


@app.route('/salary/<int:id>/delete')
@login_required
@admin_required
def salary_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM salary_info WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('已删除。', 'info')
    return redirect(url_for('salary.salary_list'))


@app.route('/salary/export')
@login_required
@admin_required
def salary_export():
    conn = db_model.get_conn()
    items = conn.execute('SELECT * FROM salary_info ORDER BY salary_year DESC, salary_month DESC').fetchall()
    conn.close()
    
    output = StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        'ID', '个人工资号', '员工姓名', '部门编号', '部门名称', 
        '年份', '月份', '岗位工资', '年功工资', '固定合计',
        '效益工资', '加班工资', '补扣工资', '独生保健补贴', '房屋补贴',
        '公积金', '养老保险', '失业保险', '医疗保险', '所得税',
        '总工资', '实发工资'
    ])
    
    for item in items:
        writer.writerow([
            item['id'], item['personal_salary_no'], item['employee_name'],
            item['department_no'], item['department_name'],
            item['salary_year'], item['salary_month'],
            item['position_salary'], item['seniority_salary'], item['fixed_total'],
            item['performance_salary'], item['overtime_salary'], item['supplement_deduct'],
            item['one_child_subsidy'], item['housing_subsidy'],
            item['housing_fund'], item['endowment_insurance'], item['unemployment_insurance'],
            item['medical_insurance'], item['income_tax'],
            item['total_salary'], item['net_salary']
        ])
    
    output.seek(0)
    return Response(
        output,
        mimetype='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename=工资数据_{datetime.now().strftime("%Y%m%d")}.csv'}
    )


@app.route('/salary/export_excel')
@login_required
@admin_required
def salary_export_excel():
    """工资信息 Excel 导出"""
    conn = db_model.get_conn()
    try:
        items = conn.execute('SELECT * FROM salary_info ORDER BY salary_year DESC, salary_month DESC').fetchall()
        salary_list = [dict(item) for item in items]
    finally:
        conn.close()
    
    from export import export_salary_excel
    invalidate_dashboard_cache()
    return export_salary_excel(salary_list)


@app.route('/employee/export_excel')
@login_required
@admin_required
def employee_export_excel():
    """员工信息 Excel 导出"""
    conn = db_model.get_conn()
    try:
        items = conn.execute('SELECT * FROM employees ORDER BY employee_no').fetchall()
        emp_list = [dict(item) for item in items]
    finally:
        conn.close()
    
    from export import export_employee_excel
    return export_employee_excel(emp_list)


@app.route('/salary/import', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_import():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('请选择要导入的CSV文件', 'error')
            return redirect(url_for('salary.salary_import'))
        
        file = request.files['file']
        if file.filename == '':
            flash('请选择文件', 'error')
            return redirect(url_for('salary.salary_import'))
        
        if file and file.filename.endswith('.csv'):
            try:
                content = file.read().decode('utf-8-sig')
                reader = csv.reader(content.splitlines())
                header = next(reader)
                
                conn = db_model.get_conn()
                imported = 0
                errors = []
                
                for i, row in enumerate(reader, start=2):
                    if len(row) < 7:
                        errors.append(f'第{i}行数据不完整')
                        continue
                    
                    try:
                        personal_salary_no = row[1].strip() if len(row) > 1 else ''
                        employee_name = row[2].strip() if len(row) > 2 else ''
                        department_no = row[3].strip() if len(row) > 3 else 'D001'
                        department_name = row[4].strip() if len(row) > 4 else ''
                        salary_year = int(row[5].strip()) if len(row) > 5 and row[5].strip() else 2024
                        salary_month = int(row[6].strip()) if len(row) > 6 and row[6].strip() else 1
                        position_salary = float(row[7].strip()) if len(row) > 7 and row[7].strip() else 0
                        seniority_salary = float(row[8].strip()) if len(row) > 8 and row[8].strip() else 0
                        fixed_total = float(row[9].strip()) if len(row) > 9 and row[9].strip() else 0
                        performance_salary = float(row[10].strip()) if len(row) > 10 and row[10].strip() else 0
                        overtime_salary = float(row[11].strip()) if len(row) > 11 and row[11].strip() else 0
                        supplement_deduct = float(row[12].strip()) if len(row) > 12 and row[12].strip() else 0
                        one_child_subsidy = float(row[13].strip()) if len(row) > 13 and row[13].strip() else 0
                        housing_subsidy = float(row[14].strip()) if len(row) > 14 and row[14].strip() else 0
                        housing_fund = float(row[15].strip()) if len(row) > 15 and row[15].strip() else 0
                        endowment_insurance = float(row[16].strip()) if len(row) > 16 and row[16].strip() else 0
                        unemployment_insurance = float(row[17].strip()) if len(row) > 17 and row[17].strip() else 0
                        medical_insurance = float(row[18].strip()) if len(row) > 18 and row[18].strip() else 0
                        income_tax = float(row[19].strip()) if len(row) > 19 and row[19].strip() else 0
                        total_salary = float(row[20].strip()) if len(row) > 20 and row[20].strip() else 0
                        net_salary = float(row[21].strip()) if len(row) > 21 and row[21].strip() else 0
                        
                        if not personal_salary_no or not employee_name:
                            errors.append(f'第{i}行缺少必填字段')
                            continue
                        
                        exists = conn.execute('SELECT id FROM salary_info WHERE personal_salary_no=? AND salary_year=? AND salary_month=?',
                                           (personal_salary_no, salary_year, salary_month)).fetchone()
                        if exists:
                            conn.execute('''UPDATE salary_info SET employee_name=?, department_no=?, department_name=?,
                                position_salary=?, seniority_salary=?, fixed_total=?, performance_salary=?,
                                overtime_salary=?, supplement_deduct=?, one_child_subsidy=?, housing_subsidy=?,
                                housing_fund=?, endowment_insurance=?, unemployment_insurance=?,
                                medical_insurance=?, income_tax=?, total_salary=?, net_salary=?
                                WHERE personal_salary_no=? AND salary_year=? AND salary_month=?''', (
                                employee_name, department_no, department_name,
                                position_salary, seniority_salary, fixed_total, performance_salary,
                                overtime_salary, supplement_deduct, one_child_subsidy, housing_subsidy,
                                housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary,
                                personal_salary_no, salary_year, salary_month))
                        else:
                            conn.execute('''INSERT INTO salary_info (
                                personal_salary_no, department_no, department_name, employee_name,
                                salary_year, salary_month, position_salary, seniority_salary, fixed_total,
                                performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                                housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary)
                                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                                personal_salary_no, department_no, department_name, employee_name,
                                salary_year, salary_month, position_salary, seniority_salary, fixed_total,
                                performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                                housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary))
                        imported += 1
                    except Exception as e:
                        errors.append(f'第{i}行导入失败: {str(e)}')
                
                conn.commit()
                conn.close()
                
                flash(f'导入完成！成功导入 {imported} 条记录', 'success')
                if errors:
                    flash(f'有 {len(errors)} 条记录导入失败', 'warning')
                
            except Exception as e:
                flash(f'文件解析失败: {str(e)}', 'error')
        
        return redirect(url_for('salary.salary_list'))
    
    return render_template('salary/import.html')


# ================ 设备管理系统 ================
def device_generic(table, form_map, template_list, template_form, list_fields=None):
    """通用增删改查装饰器，避免重复代码"""
    pass


@app.route('/device/info')
@login_required
@admin_required
def device_info_list():
    keyword = request.args.get('q', '').strip()
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM device_info WHERE device_name LIKE ? ORDER BY created_at DESC", ('%' + keyword + '%',)).fetchall()
    else:
        items = conn.execute("SELECT * FROM device_info ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('device/info_list.html', items=items, keyword=keyword)


@app.route('/device/info/add', methods=['GET', 'POST'])
@login_required
@admin_required
def device_info_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO device_info (device_code, device_name, supplier, spec_model, unit_price, manufacturer, remark) VALUES (?,?,?,?,?,?,?)', (
            get_form('device_code'), get_form('device_name', '-'), get_form('supplier'),
            get_form('spec_model'), get_float('unit_price'), get_form('manufacturer'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('设备信息已添加。', 'success')
        return redirect(url_for('device_info_list'))
    return render_template('device/info_form.html', item=None, title='新增设备', action='add')


@app.route('/device/info/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def device_info_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM device_info WHERE id=?', (id,)).fetchone()
    conn.close()
    if not item:
        return redirect(url_for('device_info_list'))
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('UPDATE device_info SET device_code=?, device_name=?, supplier=?, spec_model=?, unit_price=?, manufacturer=?, remark=? WHERE id=?', (
            get_form('device_code'), get_form('device_name'), get_form('supplier'),
            get_form('spec_model'), get_float('unit_price'), get_form('manufacturer'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('已更新。', 'success')
        return redirect(url_for('device_info_list'))
    return render_template('device/info_form.html', item=item, title='编辑设备', action='edit')


@app.route('/device/info/<int:id>/delete')
@login_required
@admin_required
def device_info_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM device_info WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('device_info_list'))


@app.route('/device/stock')
@login_required
@admin_required
def device_stock_list():
    keyword = request.args.get('q', '').strip()
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM device_stock WHERE device_name LIKE ? ORDER BY updated_at DESC", ('%' + keyword + '%',)).fetchall()
    else:
        items = conn.execute("SELECT * FROM device_stock ORDER BY updated_at DESC").fetchall()
    conn.close()
    return render_template('device/stock_list.html', items=items, keyword=keyword)


@app.route('/device/stock/add', methods=['GET', 'POST'])
@login_required
@admin_required
def device_stock_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO device_stock (device_code, device_name, stock_quantity, device_status, critical_value, storage_location, remark) VALUES (?,?,?,?,?,?,?)', (
            get_form('device_code'), get_form('device_name', '-'),
            get_int('stock_quantity'), get_form('device_status', '正常'),
            get_int('critical_value'), get_form('storage_location'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('库存已添加。', 'success')
        return redirect(url_for('device_stock_list'))
    return render_template('device/stock_form.html', item=None, title='新增库存', action='add')


@app.route('/device/stock/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def device_stock_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM device_stock WHERE id=?', (id,)).fetchone()
    conn.close()
    if not item:
        return redirect(url_for('device_stock_list'))
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('UPDATE device_stock SET device_code=?, device_name=?, stock_quantity=?, device_status=?, critical_value=?, storage_location=?, remark=? WHERE id=?', (
            get_form('device_code'), get_form('device_name'), get_int('stock_quantity'),
            get_form('device_status'), get_int('critical_value'), get_form('storage_location'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('已更新。', 'success')
        return redirect(url_for('device_stock_list'))
    return render_template('device/stock_form.html', item=item, title='编辑库存', action='edit')


@app.route('/device/stock/<int:id>/delete')
@login_required
@admin_required
def device_stock_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM device_stock WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('device_stock_list'))


@app.route('/device/inout')
@login_required
@admin_required
def device_inout_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM device_inout ORDER BY operation_date DESC").fetchall()
    conn.close()
    return render_template('device/inout_list.html', items=items)


@app.route('/device/inout/add', methods=['GET', 'POST'])
@login_required
@admin_required
def device_inout_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO device_inout (device_code, device_name, operation_type, recipient, quantity, source, destination, handler, operation_date, remark) VALUES (?,?,?,?,?,?,?,?,?,?)', (
            get_form('device_code'), get_form('device_name', '-'),
            get_form('operation_type', '入库'), get_form('recipient'), get_int('quantity'),
            get_form('source'), get_form('destination'), get_form('handler'),
            get_date('operation_date', datetime.now().strftime('%Y-%m-%d')), get_form('remark')))
        conn.commit()
        conn.close()
        flash('出入库记录已添加。', 'success')
        return redirect(url_for('device_inout_list'))
    return render_template('device/inout_form.html', item=None, title='新增出入库记录', action='add')


@app.route('/device/inout/<int:id>/delete')
@login_required
@admin_required
def device_inout_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM device_inout WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('device_inout_list'))


@app.route('/device/purchase')
@login_required
@admin_required
def device_purchase_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM device_purchase ORDER BY purchase_date DESC").fetchall()
    conn.close()
    return render_template('device/purchase_list.html', items=items)


@app.route('/device/purchase/add', methods=['GET', 'POST'])
@login_required
@admin_required
def device_purchase_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO device_purchase (device_code, device_name, purchase_quantity, purchase_date, remark) VALUES (?,?,?,?,?)', (
            get_form('device_code'), get_form('device_name', '-'),
            get_int('purchase_quantity'),
            get_date('purchase_date', datetime.now().strftime('%Y-%m-%d')),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('采购记录已添加。', 'success')
        return redirect(url_for('device_purchase_list'))
    return render_template('device/purchase_form.html', item=None, title='新增采购', action='add')


@app.route('/device/purchase/<int:id>/delete')
@login_required
@admin_required
def device_purchase_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM device_purchase WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('device_purchase_list'))


@app.route('/device/export')
@login_required
@admin_required
def device_export():
    export_type = request.args.get('type', 'info')
    tables = {
        'info': ('device_info', '设备基本信息', ['id', 'device_code', 'device_name', 'supplier', 'spec_model', 'unit_price', 'manufacturer', 'purchase_date', 'remark']),
        'stock': ('device_stock', '设备库存信息', ['id', 'device_code', 'device_name', 'stock_quantity', 'device_status', 'critical_value', 'storage_location', 'remark']),
        'inout': ('device_inout', '设备出入库记录', ['id', 'device_code', 'device_name', 'operation_type', 'recipient', 'quantity', 'source', 'destination', 'handler', 'operation_date', 'remark']),
        'purchase': ('device_purchase', '设备采购清单', ['id', 'device_code', 'device_name', 'purchase_quantity', 'purchase_date', 'remark']),
    }
    
    table_name, file_prefix, fields = tables.get(export_type, tables['info'])
    conn = db_model.get_conn()
    items = conn.execute(f'SELECT * FROM {table_name} ORDER BY created_at DESC').fetchall()
    conn.close()
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(fields)
    
    for item in items:
        writer.writerow([item[f] for f in fields])
    
    output.seek(0)
    return Response(
        output,
        mimetype='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename={file_prefix}_{datetime.now().strftime("%Y%m%d")}.csv'}
    )


# ================ 采购供应管理系统 ================
@app.route('/procurement/suppliers')
@login_required
@admin_required
def supplier_list():
    keyword = request.args.get('q', '').strip()
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM suppliers WHERE supplier_name LIKE ? ORDER BY created_at DESC", ('%' + keyword + '%',)).fetchall()
    else:
        items = conn.execute("SELECT * FROM suppliers ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('procurement/supplier_list.html', items=items, keyword=keyword)


@app.route('/procurement/suppliers/add', methods=['GET', 'POST'])
@login_required
@admin_required
def supplier_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO suppliers (supplier_name, contact_person, person_in_charge, phone, zip_code, fax, address, supplier_type, quality_system) VALUES (?,?,?,?,?,?,?,?,?)', (
            get_form('supplier_name', '-'), get_form('contact_person'), get_form('person_in_charge'),
            get_form('phone'), get_form('zip_code'), get_form('fax'), get_form('address'),
            get_form('supplier_type'), get_form('quality_system')))
        conn.commit()
        conn.close()
        flash('供应商已添加。', 'success')
        return redirect(url_for('supplier_list'))
    return render_template('procurement/supplier_form.html', item=None, title='新增供应商', action='add')


@app.route('/procurement/suppliers/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def supplier_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM suppliers WHERE id=?', (id,)).fetchone()
    conn.close()
    if not item:
        return redirect(url_for('supplier_list'))
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('UPDATE suppliers SET supplier_name=?, contact_person=?, person_in_charge=?, phone=?, zip_code=?, fax=?, address=?, supplier_type=?, quality_system=? WHERE id=?', (
            get_form('supplier_name'), get_form('contact_person'), get_form('person_in_charge'),
            get_form('phone'), get_form('zip_code'), get_form('fax'), get_form('address'),
            get_form('supplier_type'), get_form('quality_system'), id))
        conn.commit()
        conn.close()
        flash('已更新。', 'success')
        return redirect(url_for('supplier_list'))
    return render_template('procurement/supplier_form.html', item=item, title='编辑供应商', action='edit')


@app.route('/procurement/suppliers/<int:id>/delete')
@login_required
@admin_required
def supplier_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM suppliers WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('supplier_list'))


@app.route('/procurement/supplier_products')
@login_required
@admin_required
def supplier_product_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM supplier_products ORDER BY created_at DESC").fetchall()
    suppliers = conn.execute("SELECT id, supplier_name FROM suppliers").fetchall()
    conn.close()
    return render_template('procurement/supplier_product_list.html', items=items, suppliers=suppliers)


@app.route('/procurement/supplier_products/add', methods=['GET', 'POST'])
@login_required
@admin_required
def supplier_product_add():
    conn = db_model.get_conn()
    suppliers = conn.execute("SELECT id, supplier_name FROM suppliers").fetchall()
    if request.method == 'POST':
        conn.execute('INSERT INTO supplier_products (supplier_id, drawing_no, model, spec, unit_price, proportion) VALUES (?,?,?,?,?,?)', (
            get_int('supplier_id'), get_form('drawing_no'), get_form('model'), get_form('spec'),
            get_float('unit_price'), get_float('proportion')))
        conn.commit()
        conn.close()
        flash('供应商产品已添加。', 'success')
        return redirect(url_for('supplier_product_list'))
    conn.close()
    return render_template('procurement/supplier_product_form.html', item=None, title='新增供应商产品', action='add', suppliers=suppliers)


@app.route('/procurement/supplier_products/<int:id>/delete')
@login_required
@admin_required
def supplier_product_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM supplier_products WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('supplier_product_list'))


@app.route('/procurement/buyers')
@login_required
@admin_required
def buyer_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM buyers ORDER BY created_at DESC").fetchall()
    conn.close()
    return render_template('procurement/buyer_list.html', items=items)


@app.route('/procurement/buyers/add', methods=['GET', 'POST'])
@login_required
@admin_required
def buyer_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO buyers (buyer_name, phone, home_address) VALUES (?,?,?)', (
            get_form('buyer_name', '-'), get_form('phone'), get_form('home_address')))
        conn.commit()
        conn.close()
        flash('采购员已添加。', 'success')
        return redirect(url_for('buyer_list'))
    return render_template('procurement/buyer_form.html', item=None, title='新增采购员', action='add')


@app.route('/procurement/buyers/<int:id>/delete')
@login_required
@admin_required
def buyer_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM buyers WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('buyer_list'))


@app.route('/procurement/buyer_evaluations')
@login_required
@admin_required
def buyer_evaluation_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM buyer_evaluations ORDER BY created_at DESC").fetchall()
    buyers = conn.execute("SELECT id, buyer_name FROM buyers").fetchall()
    conn.close()
    return render_template('procurement/buyer_evaluation_list.html', items=items, buyers=buyers)


@app.route('/procurement/buyer_evaluations/add', methods=['GET', 'POST'])
@login_required
@admin_required
def buyer_evaluation_add():
    conn = db_model.get_conn()
    buyers = conn.execute("SELECT id, buyer_name FROM buyers").fetchall()
    if request.method == 'POST':
        conn.execute('INSERT INTO buyer_evaluations (evaluation_param, evaluation_value, buyer_id) VALUES (?,?,?)', (
            get_form('evaluation_param'), get_float('evaluation_value'), get_int('buyer_id')))
        conn.commit()
        conn.close()
        flash('采购员评价已添加。', 'success')
        return redirect(url_for('buyer_evaluation_list'))
    conn.close()
    return render_template('procurement/buyer_evaluation_form.html', item=None, title='新增采购员评价', action='add', buyers=buyers)


@app.route('/procurement/buyer_evaluations/<int:id>/delete')
@login_required
@admin_required
def buyer_evaluation_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM buyer_evaluations WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('buyer_evaluation_list'))


@app.route('/procurement/reserve_quota')
@login_required
@admin_required
def reserve_quota_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM reserve_quota ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/reserve_quota_list.html', items=items)


@app.route('/procurement/reserve_quota/add', methods=['GET', 'POST'])
@login_required
@admin_required
def reserve_quota_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO reserve_quota (material_name, standard_quota, high_quota, low_quota) VALUES (?,?,?,?)', (
            get_form('material_name', '-'), get_int('standard_quota'),
            get_int('high_quota'), get_int('low_quota')))
        conn.commit()
        conn.close()
        flash('储备定额已添加。', 'success')
        return redirect(url_for('reserve_quota_list'))
    return render_template('procurement/reserve_quota_form.html', item=None, title='新增储备定额', action='add')


@app.route('/procurement/reserve_quota/<int:id>/delete')
@login_required
@admin_required
def reserve_quota_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM reserve_quota WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('reserve_quota_list'))


@app.route('/procurement/quality_eval_params')
@login_required
@admin_required
def quality_eval_param_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM quality_eval_params ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/quality_eval_param_list.html', items=items)


@app.route('/procurement/quality_eval_params/add', methods=['GET', 'POST'])
@login_required
@admin_required
def quality_eval_param_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO quality_eval_params (param_range, result_level) VALUES (?,?)', (
            get_form('param_range', '-'), get_form('result_level', '-')))
        conn.commit()
        conn.close()
        flash('评价参数已添加。', 'success')
        return redirect(url_for('quality_eval_param_list'))
    return render_template('procurement/quality_eval_param_form.html', item=None, title='新增评价参数', action='add')


@app.route('/procurement/quality_eval_params/<int:id>/delete')
@login_required
@admin_required
def quality_eval_param_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM quality_eval_params WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('quality_eval_param_list'))


@app.route('/procurement/purchase_plans')
@login_required
@admin_required
def purchase_plan_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM purchase_plans ORDER BY plan_date DESC").fetchall()
    conn.close()
    return render_template('procurement/purchase_plan_list.html', items=items)


@app.route('/procurement/purchase_plans/add', methods=['GET', 'POST'])
@login_required
@admin_required
def purchase_plan_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO purchase_plans (drawing_no, material_name, unit, quantity, supplier, plan_date, remark) VALUES (?,?,?,?,?,?,?)', (
            get_form('drawing_no'), get_form('material_name', '-'), get_form('unit'),
            get_float('quantity'), get_form('supplier'),
            get_date('plan_date', datetime.now().strftime('%Y-%m-%d')),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('采购计划已添加。', 'success')
        return redirect(url_for('purchase_plan_list'))
    return render_template('procurement/purchase_plan_form.html', item=None, title='新增采购计划', action='add')


@app.route('/procurement/purchase_plans/<int:id>/delete')
@login_required
@admin_required
def purchase_plan_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM purchase_plans WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('purchase_plan_list'))


@app.route('/procurement/contracts')
@login_required
@admin_required
def contract_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM product_contracts ORDER BY sign_date DESC").fetchall()
    conn.close()
    return render_template('procurement/contract_list.html', items=items)


@app.route('/procurement/contracts/add', methods=['GET', 'POST'])
@login_required
@admin_required
def contract_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO product_contracts (contract_no, contract_terms, supplier, total_amount, sign_date, remark) VALUES (?,?,?,?,?,?)', (
            get_form('contract_no'), get_form('contract_terms'), get_form('supplier', '-'),
            get_float('total_amount'),
            get_date('sign_date', datetime.now().strftime('%Y-%m-%d')),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('合同已添加。', 'success')
        return redirect(url_for('contract_list'))
    return render_template('procurement/contract_form.html', item=None, title='新增订货合同', action='add')


@app.route('/procurement/contracts/<int:id>/delete')
@login_required
@admin_required
def contract_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM product_contracts WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('contract_list'))


@app.route('/procurement/supply_notices')
@login_required
@admin_required
def supply_notice_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM supply_plan_notices ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/supply_notice_list.html', items=items)


@app.route('/procurement/supply_notices/add', methods=['GET', 'POST'])
@login_required
@admin_required
def supply_notice_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO supply_plan_notices (supplier_name, material_name, spec_model, unit, supply_quantity, arrival_date, unit_price, remark) VALUES (?,?,?,?,?,?,?,?)', (
            get_form('supplier_name'), get_form('material_name', '-'), get_form('spec_model'),
            get_form('unit'), get_float('supply_quantity'),
            get_date('arrival_date'), get_float('unit_price'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('供货计划通知单已添加。', 'success')
        return redirect(url_for('supply_notice_list'))
    return render_template('procurement/supply_notice_form.html', item=None, title='新增供货计划', action='add')


@app.route('/procurement/supply_notices/<int:id>/delete')
@login_required
@admin_required
def supply_notice_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM supply_plan_notices WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('supply_notice_list'))


@app.route('/procurement/plan_tracking')
@login_required
@admin_required
def plan_tracking_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM plan_tracking ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/plan_tracking_list.html', items=items)


@app.route('/procurement/plan_tracking/add', methods=['GET', 'POST'])
@login_required
@admin_required
def plan_tracking_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO plan_tracking (drawing_no, material_name, unit, supplier_name, current_stock, supply_quantity, arrived_quantity, purchase_status, quality_status, invoice_status, remark) VALUES (?,?,?,?,?,?,?,?,?,?,?)', (
            get_form('drawing_no'), get_form('material_name', '-'), get_form('unit'),
            get_form('supplier_name'), get_float('current_stock'),
            get_float('supply_quantity'), get_float('arrived_quantity'),
            get_form('purchase_status'), get_form('quality_status'),
            get_form('invoice_status'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('计划跟踪记录已添加。', 'success')
        return redirect(url_for('plan_tracking_list'))
    return render_template('procurement/plan_tracking_form.html', item=None, title='新增计划跟踪', action='add')


@app.route('/procurement/plan_tracking/<int:id>/delete')
@login_required
@admin_required
def plan_tracking_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM plan_tracking WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('plan_tracking_list'))


@app.route('/procurement/inspections')
@login_required
@admin_required
def inspection_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM inspection_requests ORDER BY arrival_date DESC").fetchall()
    conn.close()
    return render_template('procurement/inspection_list.html', items=items)


@app.route('/procurement/inspections/add', methods=['GET', 'POST'])
@login_required
@admin_required
def inspection_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO inspection_requests (arrival_date, component_name, drawing_no, per_unit_quantity, quantity, inspection_result, remark) VALUES (?,?,?,?,?,?,?)', (
            get_date('arrival_date', datetime.now().strftime('%Y-%m-%d')),
            get_form('component_name', '-'), get_form('drawing_no'),
            get_float('per_unit_quantity'), get_float('quantity'),
            get_form('inspection_result'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('请检单已添加。', 'success')
        return redirect(url_for('inspection_list'))
    return render_template('procurement/inspection_form.html', item=None, title='新增请检单', action='add')


@app.route('/procurement/inspections/<int:id>/delete')
@login_required
@admin_required
def inspection_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM inspection_requests WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('inspection_list'))


@app.route('/procurement/expenses')
@login_required
@admin_required
def expense_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM department_expenses ORDER BY occur_date DESC").fetchall()
    conn.close()
    return render_template('procurement/expense_list.html', items=items)


@app.route('/procurement/expenses/add', methods=['GET', 'POST'])
@login_required
@admin_required
def expense_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO department_expenses (expense_name, expense_amount, occur_date, recorder, record_date) VALUES (?,?,?,?,?)', (
            get_form('expense_name', '-'), get_float('expense_amount'),
            get_date('occur_date', datetime.now().strftime('%Y-%m-%d')),
            get_form('recorder'),
            datetime.now().strftime('%Y-%m-%d')))
        conn.commit()
        conn.close()
        flash('费用记录已添加。', 'success')
        return redirect(url_for('expense_list'))
    return render_template('procurement/expense_form.html', item=None, title='新增费用记录', action='add')


@app.route('/procurement/expenses/<int:id>/delete')
@login_required
@admin_required
def expense_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM department_expenses WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('expense_list'))


@app.route('/procurement/quality_performance')
@login_required
@admin_required
def quality_performance_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM quality_performances ORDER BY analysis_date DESC").fetchall()
    conn.close()
    return render_template('procurement/quality_performance_list.html', items=items)


@app.route('/procurement/quality_performance/add', methods=['GET', 'POST'])
@login_required
@admin_required
def quality_performance_add():
    if request.method == 'POST':
        order_q = get_float('order_quantity')
        arrival_q = get_float('arrival_quantity')
        unq_q = get_float('unqualified_quantity')
        compliance = round((arrival_q / order_q * 100), 2) if order_q > 0 else 0
        qualified = round(((arrival_q - unq_q) / arrival_q * 100), 2) if arrival_q > 0 else 100
        score = round((compliance + qualified) / 2, 2)
        if score > 85:
            level = '一级'
        elif score > 70:
            level = '二级'
        else:
            level = '三级'
        conn = db_model.get_conn()
        conn.execute('INSERT INTO quality_performances (supplier, buyer, product_name, order_quantity, arrival_quantity, unqualified_quantity, compliance_rate, qualified_rate, score, level, analysis_date) VALUES (?,?,?,?,?,?,?,?,?,?,?)', (
            get_form('supplier', '-'), get_form('buyer'), get_form('product_name'),
            order_q, arrival_q, unq_q, compliance, qualified, score, level,
            datetime.now().strftime('%Y-%m-%d')))
        conn.commit()
        conn.close()
        flash('质量业绩分析已添加（系统自动计算评分与等级）。', 'success')
        return redirect(url_for('quality_performance_list'))
    return render_template('procurement/quality_performance_form.html', item=None, title='新增质量业绩分析', action='add')


@app.route('/procurement/quality_performance/<int:id>/delete')
@login_required
@admin_required
def quality_performance_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM quality_performances WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('quality_performance_list'))


@app.route('/procurement/workshop_plans')
@login_required
@admin_required
def workshop_plan_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM workshop_plans ORDER BY plan_date DESC").fetchall()
    conn.close()
    return render_template('procurement/workshop_plan_list.html', items=items)


@app.route('/procurement/workshop_plans/add', methods=['GET', 'POST'])
@login_required
@admin_required
def workshop_plan_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO workshop_plans (drawing_no, model, product_name, quantity, unit, workshop_name, plan_date) VALUES (?,?,?,?,?,?,?)', (
            get_form('drawing_no'), get_form('model'), get_form('product_name', '-'),
            get_float('quantity'), get_form('unit'), get_form('workshop_name'),
            get_date('plan_date', datetime.now().strftime('%Y-%m-%d'))))
        conn.commit()
        conn.close()
        flash('车间生产计划已添加。', 'success')
        return redirect(url_for('workshop_plan_list'))
    return render_template('procurement/workshop_plan_form.html', item=None, title='新增车间生产计划', action='add')


@app.route('/procurement/workshop_plans/<int:id>/delete')
@login_required
@admin_required
def workshop_plan_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM workshop_plans WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('workshop_plan_list'))


@app.route('/procurement/cost_analyses')
@login_required
@admin_required
def cost_analysis_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT id, supplier, product_name, quantity, unit_price, total_amount, analysis_date FROM cost_analyses ORDER BY analysis_date DESC").fetchall()
    conn.close()
    items = [dict(item) for item in items]
    return render_template('procurement/cost_analysis_list.html', items=items)


@app.route('/procurement/cost_analyses/add', methods=['GET', 'POST'])
@login_required
@admin_required
def cost_analysis_add():
    if request.method == 'POST':
        qty = get_float('quantity')
        price = get_float('unit_price')
        conn = db_model.get_conn()
        conn.execute('INSERT INTO cost_analyses (supplier, product_name, quantity, unit_price, total_amount, analysis_date) VALUES (?,?,?,?,?,?)', (
            get_form('supplier', '-'), get_form('product_name', '-'),
            qty, price, qty * price,
            datetime.now().strftime('%Y-%m-%d')))
        conn.commit()
        conn.close()
        flash('成本分析记录已添加。', 'success')
        return redirect(url_for('cost_analysis_list'))
    return render_template('procurement/cost_analysis_form.html', item=None, title='新增成本分析', action='add')


@app.route('/procurement/cost_analyses/<int:id>/delete')
@login_required
@admin_required
def cost_analysis_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM cost_analyses WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('cost_analysis_list'))


@app.route('/procurement/quality_rectifications')
@login_required
@admin_required
def quality_rectification_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM quality_rectification ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/quality_rectification_list.html', items=items)


@app.route('/procurement/quality_rectifications/add', methods=['GET', 'POST'])
@login_required
@admin_required
def quality_rectification_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO quality_rectification (quality_no, reason_analysis, measures, execute_date, send_date, receive_date, receive_feedback, supplier_signature) VALUES (?,?,?,?,?,?,?,?)', (
            get_form('quality_no'), get_form('reason_analysis'), get_form('measures'),
            get_date('execute_date'), get_date('send_date'), get_date('receive_date'),
            get_form('receive_feedback'), get_form('supplier_signature')))
        conn.commit()
        conn.close()
        flash('质量整改确认已添加。', 'success')
        return redirect(url_for('quality_rectification_list'))
    return render_template('procurement/quality_rectification_form.html', item=None, title='新增质量整改', action='add')


@app.route('/procurement/quality_rectifications/<int:id>/delete')
@login_required
@admin_required
def quality_rectification_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM quality_rectification WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('quality_rectification_list'))


@app.route('/procurement/unqualified_notices')
@login_required
@admin_required
def unqualified_notice_list():
    conn = db_model.get_conn()
    items = conn.execute("SELECT * FROM unqualified_notices ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('procurement/unqualified_notice_list.html', items=items)


@app.route('/procurement/unqualified_notices/add', methods=['GET', 'POST'])
@login_required
@admin_required
def unqualified_notice_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('INSERT INTO unqualified_notices (supplier_name, quality_no, department_opinion, return_date, handle_date, manager_signature) VALUES (?,?,?,?,?,?)', (
            get_form('supplier_name', '-'), get_form('quality_no'),
            get_form('department_opinion'), get_date('return_date'),
            get_date('handle_date'), get_form('manager_signature')))
        conn.commit()
        conn.close()
        flash('不合格品处理通知单已添加。', 'success')
        return redirect(url_for('unqualified_notice_list'))
    return render_template('procurement/unqualified_notice_form.html', item=None, title='新增不合格品处理', action='add')


@app.route('/procurement/unqualified_notices/<int:id>/delete')
@login_required
@admin_required
def unqualified_notice_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM unqualified_notices WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('unqualified_notice_list'))


# 注入当前用户到所有模板
# ================ 新增模块：员工档案管理 ================
@app.route('/employee/list')
@login_required
@admin_required
def employee_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM employees WHERE employee_no LIKE ? OR employee_name LIKE ? OR department LIKE ?",
                             ('%' + keyword + '%', '%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM employees ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('employee/list.html', items=items, keyword=keyword)

@app.route('/employee/add', methods=['GET', 'POST'])
@login_required
@admin_required
def employee_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO employees (employee_no, employee_name, gender, birth_date, phone, email, id_card, department, position, hire_date, status, education, address, emergency_contact, emergency_phone, remark)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('gender'), get_form('birth_date'),
                      get_form('phone'), get_form('email'), get_form('id_card'), get_form('department'),
                      get_form('position'), get_form('hire_date'), get_form('status'), get_form('education'),
                      get_form('address'), get_form('emergency_contact'), get_form('emergency_phone'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('员工档案已添加。', 'success')
        return redirect(url_for('employee_list'))
    return render_template('employee/form.html')

@app.route('/employee/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def employee_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM employees WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE employees SET employee_no=?, employee_name=?, gender=?, birth_date=?, phone=?, email=?, id_card=?, department=?, position=?, hire_date=?, status=?, education=?, address=?, emergency_contact=?, emergency_phone=?, remark=? WHERE id=?''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('gender'), get_form('birth_date'),
                      get_form('phone'), get_form('email'), get_form('id_card'), get_form('department'),
                      get_form('position'), get_form('hire_date'), get_form('status'), get_form('education'),
                      get_form('address'), get_form('emergency_contact'), get_form('emergency_phone'), get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('员工档案已更新。', 'success')
        return redirect(url_for('employee_list'))
    conn.close()
    return render_template('employee/form.html', item=item)

@app.route('/employee/<int:id>/delete')
@login_required
@admin_required
def employee_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM employees WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('员工档案已删除。', 'info')
    return redirect(url_for('employee_list'))


@app.route('/employee/info/<int:id>')
@login_required
def employee_info(id):
    """员工查看个人信息"""
    user = current_user()
    conn = db_model.get_conn()
    
    if user['user_type'] == 'admin':
        # 管理员可以查看任何员工
        emp = conn.execute('SELECT * FROM employees WHERE id=?', (id,)).fetchone()
    else:
        # 员工只能查看自己的信息
        emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    conn.close()
    
    if not emp:
        flash('未找到该员工信息', 'danger')
        return redirect(url_for('dashboard'))
    
    return render_template('employee/info.html', emp=emp)


@app.route('/employee/profile/edit', methods=['GET', 'POST'])
@login_required
def employee_profile_edit():
    """员工修改个人信息"""
    user = current_user()
    conn = db_model.get_conn()
    emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    if request.method == 'POST':
        phone = get_form('phone')
        email = get_form('email')
        address = get_form('address')
        emergency_contact = get_form('emergency_contact')
        emergency_phone = get_form('emergency_phone')
        
        conn.execute('''UPDATE employees SET 
            phone=?, email=?, address=?, emergency_contact=?, emergency_phone=? 
            WHERE employee_no=?''',
            (phone, email, address, emergency_contact, emergency_phone, user['username']))
        conn.commit()
        conn.close()
        
        flash('个人信息已更新', 'success')
        return redirect(url_for('employee_info', id=emp['id']))
    
    conn.close()
    return render_template('employee/profile_edit.html', emp=emp)


@app.route('/employee/password/change', methods=['GET', 'POST'])
@login_required
def employee_change_password():
    """员工修改登录密码"""
    user = current_user()
    
    if request.method == 'POST':
        old_password = request.form.get('old_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        conn = db_model.get_conn()
        u = conn.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone()
        
        if not security.verify_password_compatible(u['password'], old_password):
            conn.close()
            flash('原密码错误', 'danger')
            return render_template('employee/password_change.html')
        
        if new_password != confirm_password:
            conn.close()
            flash('两次输入的新密码不一致', 'danger')
            return render_template('employee/password_change.html')
        
        if len(new_password) < 6:
            conn.close()
            flash('新密码长度不能少于6位', 'danger')
            return render_template('employee/password_change.html')
        
        conn.execute('UPDATE users SET password=? WHERE id=?', (security.hash_password(new_password), user['id']))
        conn.commit()
        conn.close()
        
        flash('密码修改成功', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('employee/password_change.html')


# ================ 员工年假查询 ================
@app.route('/employee/leave/balance')
@login_required
def employee_leave_balance():
    """员工查看年假余额"""
    user = current_user()
    conn = db_model.get_conn()
    emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    # 计算工龄
    hire_date = emp['hire_date'] if emp else None
    total_days = 5  # 默认5天
    if hire_date:
        hire_year = int(hire_date[:4])
        current_year = datetime.now().year
        work_years = current_year - hire_year
        if work_years >= 20:
            total_days = 15
        elif work_years >= 10:
            total_days = 10
    
    # 获取已使用的年假
    leave_records = conn.execute('''
        SELECT * FROM leave_requests 
        WHERE employee_no=? AND leave_type='年假' AND status='已批准'
        ORDER BY start_date DESC
    ''', (user['username'],)).fetchall()
    
    used_days = sum([r['days'] for r in leave_records])
    remaining_days = max(0, total_days - used_days)
    
    conn.close()
    
    return render_template('employee/my_leave_balance.html', 
                           total_days=total_days,
                           used_days=used_days,
                           remaining_days=remaining_days,
                           leave_records=leave_records)


# ================ 员工加班申请 ================
@app.route('/employee/overtime/list')
@login_required
def employee_overtime_list():
    """员工加班记录列表"""
    user = current_user()
    conn = db_model.get_conn()
    items = conn.execute('''
        SELECT * FROM overtime_records 
        WHERE employee_no=? 
        ORDER BY overtime_date DESC
    ''', (user['username'],)).fetchall()
    conn.close()
    return render_template('employee/overtime_list.html', items=items)


@app.route('/employee/overtime/add', methods=['GET', 'POST'])
@login_required
def employee_overtime_add():
    """员工申请加班"""
    user = current_user()
    conn = db_model.get_conn()
    emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    if request.method == 'POST':
        overtime_date = request.form.get('overtime_date')
        overtime_type = request.form.get('overtime_type')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        hours = request.form.get('hours') or 0
        reason = request.form.get('reason')
        
        conn.execute('''INSERT INTO overtime_records 
            (employee_no, employee_name, overtime_date, overtime_type, start_time, end_time, hours, reason, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (user['username'], emp['employee_name'], overtime_date, overtime_type, 
             start_time, end_time, float(hours), reason, '待审批'))
        conn.commit()
        conn.close()
        flash('加班申请已提交', 'success')
        return redirect(url_for('employee_overtime_list'))
    
    conn.close()
    return render_template('employee/overtime_form.html', emp=emp)


# ================ 员工报销申请 ================
@app.route('/employee/reimbursement/list')
@login_required
def employee_reimbursement_list():
    """员工报销记录列表"""
    user = current_user()
    conn = db_model.get_conn()
    items = conn.execute('''
        SELECT * FROM reimbursements 
        WHERE employee_no=? 
        ORDER BY apply_date DESC
    ''', (user['username'],)).fetchall()
    conn.close()
    return render_template('employee/reimbursement_list.html', items=items)


@app.route('/employee/reimbursement/add', methods=['GET', 'POST'])
@login_required
def employee_reimbursement_add():
    """员工申请报销"""
    user = current_user()
    conn = db_model.get_conn()
    emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    if request.method == 'POST':
        reimbursement_type = request.form.get('reimbursement_type')
        amount = float(request.form.get('amount', 0))
        apply_date = request.form.get('apply_date') or datetime.now().strftime('%Y-%m-%d')
        description = request.form.get('description')
        
        conn.execute('''INSERT INTO reimbursements 
            (employee_no, employee_name, reimbursement_type, amount, apply_date, description, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (user['username'], emp['employee_name'], reimbursement_type, 
             amount, apply_date, description, '待审批'))
        conn.commit()
        conn.close()
        flash('报销申请已提交', 'success')
        return redirect(url_for('employee_reimbursement_list'))
    
    conn.close()
    return render_template('employee/reimbursement_form.html', emp=emp)


# ================ 员工工资条详情 ================
@app.route('/employee/salary/<int:id>')
@login_required
def employee_salary_detail(id):
    """员工查看工资条详情"""
    user = current_user()
    conn = db_model.get_conn()
    
    salary = conn.execute('SELECT * FROM salary_info WHERE id=?', (id,)).fetchone()
    
    if not salary:
        conn.close()
        flash('未找到该工资记录', 'danger')
        return redirect(url_for('salary.salary_list'))
    
    # 员工只能查看自己的工资
    if user['user_type'] != 'admin' and user['username'] not in (salary['personal_salary_no'] or ''):
        conn.close()
        flash('您无权查看此工资记录', 'danger')
        return redirect(url_for('salary.salary_list'))
    
    conn.close()
    return render_template('employee/salary_detail.html', salary=salary)


# ================ 员工通讯录 ================
@app.route('/employee/contacts')
@login_required
def employee_contacts():
    """公司通讯录"""
    user = current_user()
    conn = db_model.get_conn()
    employees = conn.execute('SELECT * FROM employees WHERE status="在职" ORDER BY department, employee_no').fetchall()
    
    # 按部门分组
    dept_emps = {}
    for emp in employees:
        dept = emp['department'] or '未分配部门'
        if dept not in dept_emps:
            dept_emps[dept] = []
        dept_emps[dept].append(emp)
    
    conn.close()
    return render_template('employee/contact_list.html', dept_emps=dept_emps)


# ================ 员工培训课程 ================
@app.route('/employee/training')
@login_required
def employee_training():
    """培训课程列表"""
    conn = db_model.get_conn()
    courses = conn.execute('SELECT * FROM training_courses ORDER BY created_at DESC LIMIT 20').fetchall()
    conn.close()
    return render_template('employee/training_courses.html', courses=courses)


# ================ 员工公告通知 ================
@app.route('/employee/notices')
@login_required
def employee_notices():
    """公告通知列表"""
    conn = db_model.get_conn()
    # 检查是否有公告表，没有就用模拟数据
    try:
        notices = conn.execute('SELECT * FROM notices ORDER BY create_date DESC LIMIT 20').fetchall()
    except Exception:
        notices = [
            {'id': 1, 'title': '关于2026年端午节放假安排的通知', 'type': '公司公告', 'type_name': '公司公告', 
             'content': '根据国务院办公厅通知，2026年端午节放假安排如下：6月19日至21日放假调休，共3天。6月22日（星期一）上班。', 
             'author': '人力资源部', 'create_date': '2026-06-10'},
            {'id': 2, 'title': '员工健康体检通知', 'type': '部门通知', 'type_name': '部门通知',
             'content': '为保障员工身体健康，公司将于7月组织年度健康体检，请各位同事提前安排好工作，按时参加体检。',
             'author': '行政部', 'create_date': '2026-06-15'},
            {'id': 3, 'title': '新员工入职培训安排', 'type': '部门通知', 'type_name': '部门通知',
             'content': '6月新入职员工请于本周五下午2点到会议室A参加入职培训，内容包括公司文化、规章制度、安全培训等。',
             'author': '人力资源部', 'create_date': '2026-06-18'},
            {'id': 4, 'title': '关于更新考勤管理制度的通知', 'type': '制度发布', 'type_name': '制度发布',
             'content': '为进一步规范考勤管理，公司对考勤管理制度进行了修订，新制度自2026年7月1日起实施，请各位员工知悉。',
             'author': '人力资源部', 'create_date': '2026-06-20'},
            {'id': 5, 'title': '2026年夏季团建活动报名', 'type': '活动通知', 'type_name': '活动通知',
             'content': '公司定于7月中旬组织夏季团建活动，地点为海边度假村，欢迎各位同事积极报名参加。',
             'author': '工会', 'create_date': '2026-06-22'},
        ]
    conn.close()
    return render_template('employee/notices.html', notices=notices)


# ================ 通知系统 API ================
@app.route('/api/notifications')
@login_required
def api_notifications_list():
    """获取用户通知列表"""
    user = current_user()
    from notification import get_user_notifications
    notifications = get_user_notifications(user['username'])
    return jsonify(notifications)


@app.route('/api/notifications/unread_count')
@login_required
def api_notifications_unread_count():
    """获取未读通知数量"""
    user = current_user()
    from notification import get_unread_count
    count = get_unread_count(user['username'])
    return jsonify({'count': count})


@app.route('/api/notifications/<int:id>/read', methods=['POST'])
@login_required
def api_notifications_mark_read(id):
    """标记通知已读"""
    user = current_user()
    from notification import mark_notification_read
    success = mark_notification_read(user['username'], id)
    return jsonify({'success': success})


@app.route('/api/notifications/read_all', methods=['POST'])
@login_required
def api_notifications_read_all():
    """标记全部已读"""
    user = current_user()
    from notification import mark_all_read
    success = mark_all_read(user['username'])
    return jsonify({'success': success})


# ================ 员工考勤统计 ================
@app.route('/employee/attendance/stats')
@login_required
def employee_attendance_stats():
    """员工考勤月度统计"""
    user = current_user()
    from datetime import datetime
    now = datetime.now()
    year = request.args.get('year', now.year, type=int)
    month = request.args.get('month', now.month, type=int)
    
    conn = db_model.get_conn()
    
    # 获取本月考勤记录
    records = conn.execute('''
        SELECT * FROM attendance 
        WHERE employee_no=? AND strftime('%Y', attendance_date)=? AND strftime('%m', attendance_date)=?
        ORDER BY attendance_date
    ''', (user['username'], str(year), f'{month:02d}')).fetchall()
    
    # 统计
    stats = {
        'total': len(records),
        'normal': sum(1 for r in records if r['status'] == '正常'),
        'late': sum(1 for r in records if r['status'] == '迟到'),
        'early': sum(1 for r in records if r['status'] == '早退'),
        'absent': sum(1 for r in records if r['status'] == '旷工'),
        'leave': sum(1 for r in records if r['status'] == '请假'),
        'trip': sum(1 for r in records if r['status'] == '出差'),
        'rate': 0,
    }
    stats['rate'] = round(stats['normal'] / stats['total'] * 100, 1) if stats['total'] > 0 else 0
    
    # 生成日历数据
    import calendar
    cal = calendar.monthcalendar(year, month)
    calendar_days = []
    record_map = {r['attendance_date']: r['status'] for r in records}
    
    for week in cal:
        for day in week:
            if day == 0:
                continue
            date_str = f'{year}-{month:02d}-{day:02d}'
            weekday = calendar.weekday(year, month, day)
            status = record_map.get(date_str, '')
            if not status and weekday >= 5:
                status = '周末'
            elif not status:
                status = '正常'
            calendar_days.append({'day': day, 'status': status})
    
    conn.close()
    
    year_month = f'{year}年{month}月'
    return render_template('employee/attendance_stats.html', 
                           stats=stats, 
                           calendar_days=calendar_days,
                           year_month=year_month)


# ================ 员工日程 ================
@app.route('/employee/schedule')
@login_required
def employee_schedule():
    """我的日程"""
    user = current_user()
    from datetime import datetime, timedelta
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    # 模拟日程数据
    schedules = [
        {'type': '会议', 'type_name': '📅 周例会', 'start_time': '09:00', 'end_time': '10:00', 
         'title': '部门周例会', 'content': '讨论本周工作进度和下周计划', 'location': '会议室A', 'organizer': '张经理'},
        {'type': '任务', 'type_name': '📋 培训', 'start_time': '14:00', 'end_time': '16:00',
         'title': '新员工培训', 'content': '公司文化及规章制度培训', 'location': '培训室B', 'organizer': 'HR小王'},
    ]
    
    # 本周日程概览
    week_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    today_weekday = datetime.now().weekday()
    week_schedule = []
    for i in range(7):
        day = (today_weekday - 0 + i) % 7
        day_date = (datetime.now() - timedelta(days=today_weekday - i)).strftime('%Y-%m-%d')
        week_schedule.append({
            'name': week_names[day],
            'count': 2 if i < 5 else 0,
            'is_today': i == 0,
            'schedule_items': schedules if i < 2 else []
        })
    
    return render_template('employee/my_schedule.html', 
                           today=today, 
                           schedules=schedules,
                           week_schedule=week_schedule)


# ================ 员工福利中心 ================
@app.route('/employee/benefits')
@login_required
def employee_benefits():
    """福利中心"""
    user = current_user()
    
    # 模拟福利状态
    benefit_status = {
        'health': 'used',
        'health_name': '已使用',
        'training': 'available',
        'training_name': '可用',
    }
    
    # 福利领取记录
    records = [
        {'type': '节日福利', 'content': '端午节礼品盒', 'date': '2026-06-10', 'status': '已领取'},
        {'type': '培训补贴', 'content': '外部培训报销800元', 'date': '2026-05-15', 'status': '已报销'},
        {'type': '年度体检', 'content': '全身体检套餐', 'date': '2026-04-20', 'status': '已完成'},
    ]
    
    return render_template('employee/benefits.html', 
                           benefit_status=benefit_status,
                           records=records)


# ================ 员工物品领用 ================
@app.route('/employee/requisition/list')
@login_required
def employee_requisition_list():
    """物品领用列表"""
    user = current_user()
    
    items = [
        {'apply_date': '2026-06-15', 'category': '办公用品', 'item_name': '签字笔', 'quantity': 5, 'purpose': '日常办公', 'status': '已批准'},
        {'apply_date': '2026-06-10', 'category': '办公用品', 'item_name': 'A4纸', 'quantity': '2箱', 'purpose': '日常办公', 'status': '已批准'},
    ]
    
    inventory = [
        {'icon': '📝', 'name': '签字笔', 'stock': 100},
        {'icon': '📄', 'name': 'A4纸', 'stock': 50},
        {'icon': '📎', 'name': '回形针', 'stock': 200},
        {'icon': '🖊️', 'name': '马克笔', 'stock': 30},
        {'icon': '📓', 'name': '笔记本', 'stock': 45},
        {'icon': '🗂️', 'name': '文件夹', 'stock': 60},
        {'icon': '✂️', 'name': '剪刀', 'stock': 15},
        {'icon': '📌', 'name': '图钉', 'stock': 80},
    ]
    
    return render_template('employee/requisition_list.html', items=items, inventory=inventory)


@app.route('/employee/requisition/add', methods=['GET', 'POST'])
@login_required
def employee_requisition_add():
    """新建物品领用申请"""
    user = current_user()
    
    if request.method == 'POST':
        # 处理提交逻辑
        category = request.form.get('category')
        item_name = request.form.get('item_name')
        quantity = request.form.get('quantity')
        purpose = request.form.get('purpose')
        
        # 这里可以添加数据库保存逻辑
        flash('物品领用申请已提交', 'success')
        return redirect(url_for('employee_requisition_list'))
    
    inventory = [
        {'name': '签字笔', 'stock': 100, 'unit': '支'},
        {'name': 'A4纸', 'stock': 50, 'unit': '箱'},
        {'name': '回形针', 'stock': 200, 'unit': '盒'},
        {'name': '马克笔', 'stock': 30, 'unit': '支'},
        {'name': '笔记本', 'stock': 45, 'unit': '本'},
        {'name': '文件夹', 'stock': 60, 'unit': '个'},
        {'name': '剪刀', 'stock': 15, 'unit': '把'},
        {'name': '图钉', 'stock': 80, 'unit': '盒'},
    ]
    
    return render_template('employee/requisition_add.html', inventory=inventory)


# ================ 员工补休申请 ================
@app.route('/employee/timeoff/convert')
@login_required
def employee_timeoff_convert():
    """加班转补休"""
    user = current_user()
    
    overtime_hours = 32.5
    used_hours = 8.0
    remaining_hours = 24.5
    
    records = [
        {'overtime_date': '2026-06-15', 'overtime_hours': 4, 'converted_hours': 4, 'apply_date': '2026-06-18', 'status': '已批准'},
        {'overtime_date': '2026-06-10', 'overtime_hours': 4, 'converted_hours': 4, 'apply_date': '2026-06-12', 'status': '已批准'},
    ]
    
    overtime_records = [
        {'overtime_date': '2026-06-20', 'overtime_type': '工作日加班', 'hours': 3, 'converted': 0},
        {'overtime_date': '2026-06-18', 'overtime_type': '周末加班', 'hours': 8, 'converted': 0},
        {'overtime_date': '2026-06-15', 'overtime_type': '工作日加班', 'hours': 4, 'converted': 4},
    ]
    
    return render_template('employee/timeoff_convert.html',
                           overtime_hours=overtime_hours,
                           used_hours=used_hours,
                           remaining_hours=remaining_hours,
                           records=records,
                           overtime_records=overtime_records)


# ================ 新增模块：考勤管理 ================
@app.route('/attendance/list')
@login_required
def attendance_list():
    user = current_user()
    keyword = request.args.get('q', '')
    year_filter = request.args.get('year', '')
    month_filter = request.args.get('month', '')
    day_filter = request.args.get('day', '')
    page, per_page, offset = get_pagination(request.args.get('page', 1), 30)
    
    conn = db_model.get_conn()
    query = 'SELECT * FROM attendance WHERE 1=1'
    count_query = 'SELECT COUNT(*) FROM attendance WHERE 1=1'
    params = []
    
    if user['user_type'] != 'admin':
        query += ' AND employee_no = ?'
        count_query += ' AND employee_no = ?'
        params.append(user['username'])
    
    if keyword:
        query += ' AND (employee_no LIKE ? OR employee_name LIKE ?)'
        count_query += ' AND (employee_no LIKE ? OR employee_name LIKE ?)'
        params.extend(['%' + keyword + '%', '%' + keyword + '%'])
    
    if year_filter:
        query += ' AND strftime("%Y", attendance_date) = ?'
        count_query += ' AND strftime("%Y", attendance_date) = ?'
        params.append(year_filter)
    
    if month_filter:
        query += ' AND strftime("%m", attendance_date) = ?'
        count_query += ' AND strftime("%m", attendance_date) = ?'
        params.append(month_filter)
    
    if day_filter:
        query += ' AND attendance_date = ?'
        count_query += ' AND attendance_date = ?'
        params.append(day_filter)
    
    total = conn.execute(count_query, params.copy()).fetchone()[0]
    query += ' ORDER BY attendance_date DESC LIMIT ? OFFSET ?'
    params.extend([per_page, offset])
    items = conn.execute(query, params).fetchall()
    conn.close()
    
    pagination = make_pagination(total, page, per_page, 'attendance_list', q=keyword, 
                                  year=year_filter, month=month_filter, day=day_filter)
    return render_template('attendance/list.html', items=items, keyword=keyword, 
                           year_filter=year_filter, month_filter=month_filter, day_filter=day_filter,
                           pagination=pagination)

@app.route('/attendance/add', methods=['GET', 'POST'])
@login_required
@admin_required
def attendance_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO attendance (employee_no, employee_name, attendance_date, check_in_time, check_out_time, status, late_minutes, early_minutes, overtime_hours, remark)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('attendance_date'),
                      get_form('check_in_time'), get_form('check_out_time'), get_form('status'),
                      get_form('late_minutes', '0'), get_form('early_minutes', '0'), get_form('overtime_hours', '0'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('考勤记录已添加。', 'success')
        return redirect(url_for('attendance_list'))
    return render_template('attendance/form.html')

@app.route('/attendance/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def attendance_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM attendance WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE attendance SET employee_no=?, employee_name=?, attendance_date=?, check_in_time=?, check_out_time=?, status=?, late_minutes=?, early_minutes=?, overtime_hours=?, remark=? WHERE id=?''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('attendance_date'),
                      get_form('check_in_time'), get_form('check_out_time'), get_form('status'),
                      get_form('late_minutes', '0'), get_form('early_minutes', '0'), get_form('overtime_hours', '0'), get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('考勤记录已更新。', 'success')
        return redirect(url_for('attendance_list'))
    conn.close()
    return render_template('attendance/form.html', item=item)

@app.route('/attendance/<int:id>/delete')
@login_required
@admin_required
def attendance_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM attendance WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('考勤记录已删除。', 'info')
    return redirect(url_for('attendance_list'))


# ================ 新增模块：请假管理 ================
@app.route('/leave/list')
@login_required
def leave_list():
    user = current_user()
    keyword = request.args.get('q', '')
    year_filter = request.args.get('year', '')
    month_filter = request.args.get('month', '')
    day_filter = request.args.get('day', '')
    page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
    
    conn = db_model.get_conn()
    query = 'SELECT * FROM leave_requests WHERE 1=1'
    count_query = 'SELECT COUNT(*) FROM leave_requests WHERE 1=1'
    params = []
    
    if user['user_type'] != 'admin':
        query += ' AND employee_no = ?'
        count_query += ' AND employee_no = ?'
        params.append(user['username'])
    
    if keyword:
        query += ' AND (employee_no LIKE ? OR employee_name LIKE ? OR leave_type LIKE ?)'
        count_query += ' AND (employee_no LIKE ? OR employee_name LIKE ? OR leave_type LIKE ?)'
        params.extend(['%' + keyword + '%', '%' + keyword + '%', '%' + keyword + '%'])
    
    if year_filter:
        query += ' AND strftime("%Y", start_date) = ?'
        count_query += ' AND strftime("%Y", start_date) = ?'
        params.append(year_filter)
    
    if month_filter:
        query += ' AND strftime("%m", start_date) = ?'
        count_query += ' AND strftime("%m", start_date) = ?'
        params.append(month_filter)
    
    if day_filter:
        query += ' AND start_date = ?'
        count_query += ' AND start_date = ?'
        params.append(day_filter)
    
    total = conn.execute(count_query, params.copy()).fetchone()[0]
    query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
    params.extend([per_page, offset])
    items = conn.execute(query, params).fetchall()
    conn.close()
    
    pagination = make_pagination(total, page, per_page, 'leave_list', q=keyword, 
                                  year=year_filter, month=month_filter, day=day_filter)
    return render_template('leave/list.html', items=items, keyword=keyword, 
                           year_filter=year_filter, month_filter=month_filter, day_filter=day_filter,
                           pagination=pagination)

@app.route('/leave/add', methods=['GET', 'POST'])
@login_required
def leave_add():
    user = current_user()
    conn = db_model.get_conn()
    
    # 如果是员工，自动获取自己的信息
    emp = None
    if user['user_type'] != 'admin':
        emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
    
    if request.method == 'POST':
        employee_no = user['username'] if user['user_type'] != 'admin' else get_form('employee_no')
        employee_name = emp['employee_name'] if emp else get_form('employee_name')
        department = emp['department'] if emp else ''
        
        conn.execute('''INSERT INTO leave_requests (employee_no, employee_name, leave_type, start_date, end_date, days, reason, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                     (employee_no, employee_name, get_form('leave_type'),
                      get_form('start_date'), get_form('end_date'), get_form('days'), get_form('reason'), '待审批'))
        conn.commit()
        conn.close()
        flash('请假申请已提交。', 'success')
        return redirect(url_for('leave_list'))
    conn.close()
    return render_template('leave/form.html', emp=emp)

@app.route('/leave/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def leave_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM leave_requests WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE leave_requests SET employee_no=?, employee_name=?, leave_type=?, start_date=?, end_date=?, days=?, reason=? WHERE id=?''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('leave_type'),
                      get_form('start_date'), get_form('end_date'), get_form('days'), get_form('reason'), id))
        conn.commit()
        conn.close()
        flash('请假申请已更新。', 'success')
        return redirect(url_for('leave_list'))
    conn.close()
    return render_template('leave/form.html', item=item)

@app.route('/leave/<int:id>/approve', methods=['GET', 'POST'])
@login_required
@admin_required
def leave_approve(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM leave_requests WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        status = get_form('status')
        conn.execute('''UPDATE leave_requests SET status=?, approver=?, approve_date=?, approve_remark=? WHERE id=?''',
                     (status, current_user()['username'], datetime.now().strftime('%Y-%m-%d'), get_form('approve_remark'), id))
        conn.commit()
        conn.close()
        flash('请假申请已审批。', 'success')
        return redirect(url_for('leave_list'))
    conn.close()
    return render_template('leave/approve.html', item=item)

@app.route('/leave/<int:id>/delete')
@login_required
@admin_required
def leave_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM leave_requests WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('请假申请已删除。', 'info')
    return redirect(url_for('leave_list'))


# ================ 新增模块：报销管理 ================
@app.route('/reimbursement/list')
@login_required
@admin_required
def reimbursement_list():
    keyword = request.args.get('q', '')
    year_filter = request.args.get('year', '')
    month_filter = request.args.get('month', '')
    day_filter = request.args.get('day', '')
    page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
    
    conn = db_model.get_conn()
    query = 'SELECT * FROM reimbursements WHERE 1=1'
    count_query = 'SELECT COUNT(*) FROM reimbursements WHERE 1=1'
    params = []
    
    if keyword:
        query += ' AND (employee_no LIKE ? OR employee_name LIKE ? OR reimbursement_type LIKE ?)'
        count_query += ' AND (employee_no LIKE ? OR employee_name LIKE ? OR reimbursement_type LIKE ?)'
        params.extend(['%' + keyword + '%', '%' + keyword + '%', '%' + keyword + '%'])
    
    if year_filter:
        query += ' AND strftime("%Y", apply_date) = ?'
        count_query += ' AND strftime("%Y", apply_date) = ?'
        params.append(year_filter)
    
    if month_filter:
        query += ' AND strftime("%m", apply_date) = ?'
        count_query += ' AND strftime("%m", apply_date) = ?'
        params.append(month_filter)
    
    if day_filter:
        query += ' AND apply_date = ?'
        count_query += ' AND apply_date = ?'
        params.append(day_filter)
    
    total = conn.execute(count_query, params.copy()).fetchone()[0]
    query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
    params.extend([per_page, offset])
    items = conn.execute(query, params).fetchall()
    conn.close()
    
    pagination = make_pagination(total, page, per_page, 'reimbursement_list', q=keyword, 
                                  year=year_filter, month=month_filter, day=day_filter)
    return render_template('reimbursement/list.html', items=items, keyword=keyword, 
                           year_filter=year_filter, month_filter=month_filter, day_filter=day_filter,
                           pagination=pagination)

@app.route('/reimbursement/add', methods=['GET', 'POST'])
@login_required
@admin_required
def reimbursement_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO reimbursements (employee_no, employee_name, reimbursement_type, amount, apply_date, description, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?)''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('reimbursement_type'),
                      get_form('amount'), get_form('apply_date'), get_form('description'), '待审批'))
        conn.commit()
        conn.close()
        flash('报销申请已提交。', 'success')
        return redirect(url_for('reimbursement_list'))
    return render_template('reimbursement/form.html')

@app.route('/reimbursement/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def reimbursement_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM reimbursements WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE reimbursements SET employee_no=?, employee_name=?, reimbursement_type=?, amount=?, apply_date=?, description=? WHERE id=?''',
                     (get_form('employee_no'), get_form('employee_name'), get_form('reimbursement_type'),
                      get_form('amount'), get_form('apply_date'), get_form('description'), id))
        conn.commit()
        conn.close()
        flash('报销申请已更新。', 'success')
        return redirect(url_for('reimbursement_list'))
    conn.close()
    return render_template('reimbursement/form.html', item=item)

@app.route('/reimbursement/<int:id>/approve', methods=['GET', 'POST'])
@login_required
@admin_required
def reimbursement_approve(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM reimbursements WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        status = get_form('status')
        conn.execute('''UPDATE reimbursements SET status=?, approver=?, approve_date=?, approve_amount=?, approve_remark=? WHERE id=?''',
                     (status, current_user()['username'], datetime.now().strftime('%Y-%m-%d'),
                      get_form('approve_amount', '0'), get_form('approve_remark'), id))
        conn.commit()
        conn.close()
        flash('报销申请已审批。', 'success')
        return redirect(url_for('reimbursement_list'))
    conn.close()
    return render_template('reimbursement/approve.html', item=item)

@app.route('/reimbursement/<int:id>/delete')
@login_required
@admin_required
def reimbursement_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM reimbursements WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('报销申请已删除。', 'info')
    return redirect(url_for('reimbursement_list'))


# ================ 新增模块：招聘管理 ================
@app.route('/recruitment/positions')
@login_required
@admin_required
def job_position_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM job_positions WHERE position_name LIKE ? OR department LIKE ? ORDER BY publish_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM job_positions ORDER BY publish_date DESC').fetchall()
    conn.close()
    return render_template('recruitment/position_list.html', items=items, keyword=keyword)


@app.route('/recruitment/positions/add', methods=['GET', 'POST'])
@login_required
@admin_required
def job_position_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO job_positions (
            position_name, department, requirements, responsibilities, education,
            experience, salary_range, position_type, status, closing_date, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('position_name'), get_form('department'), get_form('requirements'),
            get_form('responsibilities'), get_form('education'), get_form('experience'),
            get_form('salary_range'), get_form('position_type'), get_form('status'),
            get_form('closing_date'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('职位已发布。', 'success')
        return redirect(url_for('job_position_list'))
    return render_template('recruitment/position_form.html')


@app.route('/recruitment/positions/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def job_position_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM job_positions WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE job_positions SET position_name=?, department=?, requirements=?, responsibilities=?,
            education=?, experience=?, salary_range=?, position_type=?, status=?, closing_date=?, remark=? WHERE id=?''', (
            get_form('position_name'), get_form('department'), get_form('requirements'),
            get_form('responsibilities'), get_form('education'), get_form('experience'),
            get_form('salary_range'), get_form('position_type'), get_form('status'),
            get_form('closing_date'), get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('职位信息已更新。', 'success')
        return redirect(url_for('job_position_list'))
    conn.close()
    return render_template('recruitment/position_form.html', item=item)


@app.route('/recruitment/positions/<int:id>/delete')
@login_required
@admin_required
def job_position_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM job_positions WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('职位已删除。', 'info')
    return redirect(url_for('job_position_list'))


@app.route('/recruitment/resumes')
@login_required
@admin_required
def resume_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM resumes WHERE candidate_name LIKE ? OR position_applied LIKE ? ORDER BY apply_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM resumes ORDER BY apply_date DESC').fetchall()
    conn.close()
    return render_template('recruitment/resume_list.html', items=items, keyword=keyword)


@app.route('/recruitment/resumes/add', methods=['GET', 'POST'])
@login_required
@admin_required
def resume_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO resumes (
            candidate_name, phone, email, gender, age, education, experience,
            position_applied, resume_file, status, source, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('candidate_name'), get_form('phone'), get_form('email'),
            get_form('gender'), get_int('age'), get_form('education'), get_form('experience'),
            get_form('position_applied'), get_form('resume_file'), get_form('status'),
            get_form('source'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('简历已添加。', 'success')
        return redirect(url_for('resume_list'))
    return render_template('recruitment/resume_form.html')


@app.route('/recruitment/resumes/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def resume_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM resumes WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE resumes SET candidate_name=?, phone=?, email=?, gender=?, age=?, education=?,
            experience=?, position_applied=?, resume_file=?, status=?, source=?, remark=? WHERE id=?''', (
            get_form('candidate_name'), get_form('phone'), get_form('email'),
            get_form('gender'), get_int('age'), get_form('education'), get_form('experience'),
            get_form('position_applied'), get_form('resume_file'), get_form('status'),
            get_form('source'), get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('简历信息已更新。', 'success')
        return redirect(url_for('resume_list'))
    conn.close()
    return render_template('recruitment/resume_form.html', item=item)


@app.route('/recruitment/resumes/<int:id>/delete')
@login_required
@admin_required
def resume_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM resumes WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('简历已删除。', 'info')
    return redirect(url_for('resume_list'))


@app.route('/recruitment/interviews')
@login_required
@admin_required
def interview_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM interviews WHERE candidate_name LIKE ? OR position_name LIKE ? ORDER BY interview_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM interviews ORDER BY interview_date DESC').fetchall()
    conn.close()
    return render_template('recruitment/interview_list.html', items=items, keyword=keyword)


@app.route('/recruitment/interviews/add', methods=['GET', 'POST'])
@login_required
@admin_required
def interview_add():
    conn = db_model.get_conn()
    resumes = conn.execute('SELECT id, candidate_name FROM resumes WHERE status="待面试"').fetchall()
    if request.method == 'POST':
        conn.execute('''INSERT INTO interviews (
            resume_id, candidate_name, position_name, interview_date, interview_time,
            interviewer, location, round, result, score, feedback)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)''', (
            get_int('resume_id'), get_form('candidate_name'), get_form('position_name'),
            get_form('interview_date'), get_form('interview_time'), get_form('interviewer'),
            get_form('location'), get_form('round'), get_form('result'), get_int('score'),
            get_form('feedback')))
        conn.commit()
        conn.close()
        flash('面试安排已添加。', 'success')
        return redirect(url_for('interview_list'))
    conn.close()
    return render_template('recruitment/interview_form.html', resumes=resumes)


@app.route('/recruitment/interviews/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def interview_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM interviews WHERE id=?', (id,)).fetchone()
    resumes = conn.execute('SELECT id, candidate_name FROM resumes').fetchall()
    if request.method == 'POST':
        conn.execute('''UPDATE interviews SET resume_id=?, candidate_name=?, position_name=?, interview_date=?,
            interview_time=?, interviewer=?, location=?, round=?, result=?, score=?, feedback=? WHERE id=?''', (
            get_int('resume_id'), get_form('candidate_name'), get_form('position_name'),
            get_form('interview_date'), get_form('interview_time'), get_form('interviewer'),
            get_form('location'), get_form('round'), get_form('result'), get_int('score'),
            get_form('feedback'), id))
        conn.commit()
        conn.close()
        flash('面试信息已更新。', 'success')
        return redirect(url_for('interview_list'))
    conn.close()
    return render_template('recruitment/interview_form.html', item=item, resumes=resumes)


@app.route('/recruitment/interviews/<int:id>/delete')
@login_required
@admin_required
def interview_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM interviews WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('面试记录已删除。', 'info')
    return redirect(url_for('interview_list'))


# ================ 新增模块：培训管理 ================
@app.route('/training/courses')
@login_required
@admin_required
def training_course_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM training_courses WHERE course_name LIKE ? OR course_code LIKE ? ORDER BY created_at DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM training_courses ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('training/course_list.html', items=items, keyword=keyword)


@app.route('/training/courses/add', methods=['GET', 'POST'])
@login_required
@admin_required
def training_course_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO training_courses (
            course_name, course_code, description, category, duration, level,
            trainer, max_participants, status, start_date, end_date, location, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('course_name'), get_form('course_code'), get_form('description'),
            get_form('category'), get_int('duration'), get_form('level'),
            get_form('trainer'), get_int('max_participants'), get_form('status'),
            get_form('start_date'), get_form('end_date'), get_form('location'),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('培训课程已添加。', 'success')
        return redirect(url_for('training_course_list'))
    return render_template('training/course_form.html')


@app.route('/training/courses/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def training_course_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM training_courses WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE training_courses SET course_name=?, course_code=?, description=?, category=?,
            duration=?, level=?, trainer=?, max_participants=?, status=?, start_date=?, end_date=?, location=?, remark=? WHERE id=?''', (
            get_form('course_name'), get_form('course_code'), get_form('description'),
            get_form('category'), get_int('duration'), get_form('level'),
            get_form('trainer'), get_int('max_participants'), get_form('status'),
            get_form('start_date'), get_form('end_date'), get_form('location'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('培训课程已更新。', 'success')
        return redirect(url_for('training_course_list'))
    conn.close()
    return render_template('training/course_form.html', item=item)


@app.route('/training/courses/<int:id>/delete')
@login_required
@admin_required
def training_course_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM training_courses WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('培训课程已删除。', 'info')
    return redirect(url_for('training_course_list'))


@app.route('/training/records')
@login_required
@admin_required
def training_record_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM training_records WHERE course_name LIKE ? OR employee_name LIKE ? ORDER BY enrollment_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM training_records ORDER BY enrollment_date DESC').fetchall()
    conn.close()
    return render_template('training/record_list.html', items=items, keyword=keyword)


@app.route('/training/records/add', methods=['GET', 'POST'])
@login_required
@admin_required
def training_record_add():
    conn = db_model.get_conn()
    courses = conn.execute('SELECT id, course_name FROM training_courses').fetchall()
    if request.method == 'POST':
        conn.execute('''INSERT INTO training_records (
            course_id, course_name, employee_no, employee_name, department,
            attendance, completion_status, score, certificate_no, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', (
            get_int('course_id'), get_form('course_name'), get_form('employee_no'),
            get_form('employee_name'), get_form('department'), get_form('attendance'),
            get_form('completion_status'), get_int('score'), get_form('certificate_no'),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('培训记录已添加。', 'success')
        return redirect(url_for('training_record_list'))
    conn.close()
    return render_template('training/record_form.html', courses=courses)


@app.route('/training/records/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def training_record_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM training_records WHERE id=?', (id,)).fetchone()
    courses = conn.execute('SELECT id, course_name FROM training_courses').fetchall()
    if request.method == 'POST':
        conn.execute('''UPDATE training_records SET course_id=?, course_name=?, employee_no=?, employee_name=?, department=?,
            attendance=?, completion_status=?, score=?, certificate_no=?, remark=? WHERE id=?''', (
            get_int('course_id'), get_form('course_name'), get_form('employee_no'),
            get_form('employee_name'), get_form('department'), get_form('attendance'),
            get_form('completion_status'), get_int('score'), get_form('certificate_no'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('培训记录已更新。', 'success')
        return redirect(url_for('training_record_list'))
    conn.close()
    return render_template('training/record_form.html', item=item, courses=courses)


@app.route('/training/records/<int:id>/delete')
@login_required
@admin_required
def training_record_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM training_records WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('培训记录已删除。', 'info')
    return redirect(url_for('training_record_list'))


@app.route('/training/materials')
@login_required
@admin_required
def training_material_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM training_materials WHERE material_name LIKE ? OR course_name LIKE ? ORDER BY upload_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM training_materials ORDER BY upload_date DESC').fetchall()
    conn.close()
    return render_template('training/material_list.html', items=items, keyword=keyword)


@app.route('/training/materials/add', methods=['GET', 'POST'])
@login_required
@admin_required
def training_material_add():
    conn = db_model.get_conn()
    courses = conn.execute('SELECT id, course_name FROM training_courses').fetchall()
    if request.method == 'POST':
        conn.execute('''INSERT INTO training_materials (
            material_name, course_id, course_name, file_path, file_type, uploaded_by, remark)
            VALUES (?,?,?,?,?,?,?)''', (
            get_form('material_name'), get_int('course_id'), get_form('course_name'),
            get_form('file_path'), get_form('file_type'), get_form('uploaded_by'),
            get_form('remark')))
        conn.commit()
        conn.close()
        flash('培训资料已添加。', 'success')
        return redirect(url_for('training_material_list'))
    conn.close()
    return render_template('training/material_form.html', courses=courses)


@app.route('/training/materials/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def training_material_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM training_materials WHERE id=?', (id,)).fetchone()
    courses = conn.execute('SELECT id, course_name FROM training_courses').fetchall()
    if request.method == 'POST':
        conn.execute('''UPDATE training_materials SET material_name=?, course_id=?, course_name=?,
            file_path=?, file_type=?, uploaded_by=?, remark=? WHERE id=?''', (
            get_form('material_name'), get_int('course_id'), get_form('course_name'),
            get_form('file_path'), get_form('file_type'), get_form('uploaded_by'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('培训资料已更新。', 'success')
        return redirect(url_for('training_material_list'))
    conn.close()
    return render_template('training/material_form.html', item=item, courses=courses)


@app.route('/training/materials/<int:id>/delete')
@login_required
@admin_required
def training_material_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM training_materials WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('培训资料已删除。', 'info')
    return redirect(url_for('training_material_list'))


# ================ 新增模块：绩效管理 ================
@app.route('/performance/appraisals')
@login_required
def performance_appraisal_list():
    user = current_user()
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    base_sql = "FROM performance_appraisals WHERE 1=1"
    params = []
    
    if user['user_type'] != 'admin':
        base_sql += " AND employee_no = ?"
        params.append(user['username'])
    
    if keyword:
        base_sql += " AND (employee_name LIKE ? OR department LIKE ?)"
        params.extend(['%' + keyword + '%', '%' + keyword + '%'])
    
    items = conn.execute("SELECT * " + base_sql + " ORDER BY appraisal_date DESC", params).fetchall()
    conn.close()
    return render_template('performance/appraisal_list.html', items=items, keyword=keyword)


@app.route('/performance/appraisals/add', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_appraisal_add():
    if request.method == 'POST':
        objectives_score = float(get_form('objectives_score', '0'))
        performance_score = float(get_form('performance_score', '0'))
        attitude_score = float(get_form('attitude_score', '0'))
        teamwork_score = float(get_form('teamwork_score', '0'))
        total_score = (objectives_score + performance_score + attitude_score + teamwork_score) / 4
        
        grade = 'C'
        if total_score >= 90:
            grade = 'A'
        elif total_score >= 80:
            grade = 'B'
        elif total_score >= 60:
            grade = 'C'
        else:
            grade = 'D'
        
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO performance_appraisals (
            employee_no, employee_name, department, appraisal_period, appraisal_date, evaluator,
            objectives_score, performance_score, attitude_score, teamwork_score, total_score, grade, comments, status)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('employee_no'), get_form('employee_name'), get_form('department'),
            get_form('appraisal_period'), get_form('appraisal_date'), get_form('evaluator'),
            objectives_score, performance_score, attitude_score, teamwork_score, total_score, grade,
            get_form('comments'), get_form('status')))
        conn.commit()
        conn.close()
        flash('绩效考核已添加。', 'success')
        return redirect(url_for('performance_appraisal_list'))
    return render_template('performance/appraisal_form.html')


@app.route('/performance/appraisals/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_appraisal_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM performance_appraisals WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        objectives_score = float(get_form('objectives_score', '0'))
        performance_score = float(get_form('performance_score', '0'))
        attitude_score = float(get_form('attitude_score', '0'))
        teamwork_score = float(get_form('teamwork_score', '0'))
        total_score = (objectives_score + performance_score + attitude_score + teamwork_score) / 4
        
        grade = 'C'
        if total_score >= 90:
            grade = 'A'
        elif total_score >= 80:
            grade = 'B'
        elif total_score >= 60:
            grade = 'C'
        else:
            grade = 'D'
        
        conn.execute('''UPDATE performance_appraisals SET employee_no=?, employee_name=?, department=?, appraisal_period=?,
            appraisal_date=?, evaluator=?, objectives_score=?, performance_score=?, attitude_score=?, teamwork_score=?,
            total_score=?, grade=?, comments=?, status=? WHERE id=?''', (
            get_form('employee_no'), get_form('employee_name'), get_form('department'),
            get_form('appraisal_period'), get_form('appraisal_date'), get_form('evaluator'),
            objectives_score, performance_score, attitude_score, teamwork_score, total_score, grade,
            get_form('comments'), get_form('status'), id))
        conn.commit()
        conn.close()
        flash('绩效考核已更新。', 'success')
        return redirect(url_for('performance_appraisal_list'))
    conn.close()
    return render_template('performance/appraisal_form.html', item=item)


@app.route('/performance/appraisals/<int:id>/delete')
@login_required
@admin_required
def performance_appraisal_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM performance_appraisals WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('绩效考核已删除。', 'info')
    return redirect(url_for('performance_appraisal_list'))


@app.route('/performance/indicators')
@login_required
@admin_required
def performance_indicator_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM performance_indicators WHERE indicator_name LIKE ? OR category LIKE ? ORDER BY created_at DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM performance_indicators ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('performance/indicator_list.html', items=items, keyword=keyword)


@app.route('/performance/indicators/add', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_indicator_add():
    if request.method == 'POST':
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO performance_indicators (indicator_name, category, weight, description, status)
            VALUES (?,?,?,?,?)''', (
            get_form('indicator_name'), get_form('category'), get_float('weight'),
            get_form('description'), get_form('status')))
        conn.commit()
        conn.close()
        flash('考核指标已添加。', 'success')
        return redirect(url_for('performance_indicator_list'))
    return render_template('performance/indicator_form.html')


@app.route('/performance/indicators/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_indicator_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM performance_indicators WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        conn.execute('''UPDATE performance_indicators SET indicator_name=?, category=?, weight=?, description=?, status=? WHERE id=?''', (
            get_form('indicator_name'), get_form('category'), get_float('weight'),
            get_form('description'), get_form('status'), id))
        conn.commit()
        conn.close()
        flash('考核指标已更新。', 'success')
        return redirect(url_for('performance_indicator_list'))
    conn.close()
    return render_template('performance/indicator_form.html', item=item)


@app.route('/performance/indicators/<int:id>/delete')
@login_required
@admin_required
def performance_indicator_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM performance_indicators WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('考核指标已删除。', 'info')
    return redirect(url_for('performance_indicator_list'))


@app.route('/performance/objectives')
@login_required
def performance_objective_list():
    user = current_user()
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    base_sql = "FROM performance_objectives WHERE 1=1"
    params = []
    
    if user['user_type'] != 'admin':
        base_sql += " AND employee_no = ?"
        params.append(user['username'])
    
    if keyword:
        base_sql += " AND (employee_name LIKE ? OR objective_title LIKE ?)"
        params.extend(['%' + keyword + '%', '%' + keyword + '%'])
    
    items = conn.execute("SELECT * " + base_sql + " ORDER BY created_at DESC", params).fetchall()
    conn.close()
    return render_template('performance/objective_list.html', items=items, keyword=keyword)


@app.route('/performance/objectives/add', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_objective_add():
    if request.method == 'POST':
        target = float(get_form('target', '0'))
        actual = float(get_form('actual', '0'))
        completion_rate = (actual / target * 100) if target > 0 else 0
        
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO performance_objectives (
            employee_no, employee_name, department, objective_title, objective_description,
            target, actual, completion_rate, period, status)
            VALUES (?,?,?,?,?,?,?,?,?,?)''', (
            get_form('employee_no'), get_form('employee_name'), get_form('department'),
            get_form('objective_title'), get_form('objective_description'), target, actual,
            completion_rate, get_form('period'), get_form('status')))
        conn.commit()
        conn.close()
        flash('绩效目标已添加。', 'success')
        return redirect(url_for('performance_objective_list'))
    return render_template('performance/objective_form.html')


@app.route('/performance/objectives/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def performance_objective_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM performance_objectives WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        target = float(get_form('target', '0'))
        actual = float(get_form('actual', '0'))
        completion_rate = (actual / target * 100) if target > 0 else 0
        
        conn.execute('''UPDATE performance_objectives SET employee_no=?, employee_name=?, department=?,
            objective_title=?, objective_description=?, target=?, actual=?, completion_rate=?, period=?, status=? WHERE id=?''', (
            get_form('employee_no'), get_form('employee_name'), get_form('department'),
            get_form('objective_title'), get_form('objective_description'), target, actual,
            completion_rate, get_form('period'), get_form('status'), id))
        conn.commit()
        conn.close()
        flash('绩效目标已更新。', 'success')
        return redirect(url_for('performance_objective_list'))
    conn.close()
    return render_template('performance/objective_form.html', item=item)


@app.route('/performance/objectives/<int:id>/delete')
@login_required
@admin_required
def performance_objective_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM performance_objectives WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('绩效目标已删除。', 'info')
    return redirect(url_for('performance_objective_list'))


# ================ 新增模块：固定资产管理 ================
@app.route('/assets/list')
@login_required
@admin_required
def fixed_asset_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM fixed_assets WHERE asset_name LIKE ? OR asset_code LIKE ? OR department LIKE ? ORDER BY created_at DESC",
                             ('%' + keyword + '%', '%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM fixed_assets ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('assets/asset_list.html', items=items, keyword=keyword)


@app.route('/assets/add', methods=['GET', 'POST'])
@login_required
@admin_required
def fixed_asset_add():
    if request.method == 'POST':
        purchase_price = float(get_form('purchase_price', '0'))
        residual_value = float(get_form('residual_value', '0'))
        useful_life = int(get_form('useful_life', '5'))
        current_value = purchase_price - ((purchase_price - residual_value) / (useful_life * 12))
        
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO fixed_assets (
            asset_code, asset_name, asset_type, brand, model, purchase_date, purchase_price,
            depreciation_method, useful_life, residual_value, current_value, location,
            responsible_person, status, department, remark)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('asset_code'), get_form('asset_name'), get_form('asset_type'),
            get_form('brand'), get_form('model'), get_form('purchase_date'), purchase_price,
            get_form('depreciation_method'), useful_life, residual_value, current_value,
            get_form('location'), get_form('responsible_person'), get_form('status'),
            get_form('department'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('固定资产已添加。', 'success')
        return redirect(url_for('fixed_asset_list'))
    return render_template('assets/asset_form.html')


@app.route('/assets/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def fixed_asset_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM fixed_assets WHERE id=?', (id,)).fetchone()
    if request.method == 'POST':
        purchase_price = float(get_form('purchase_price', '0'))
        residual_value = float(get_form('residual_value', '0'))
        useful_life = int(get_form('useful_life', '5'))
        current_value = purchase_price - ((purchase_price - residual_value) / (useful_life * 12))
        
        conn.execute('''UPDATE fixed_assets SET asset_code=?, asset_name=?, asset_type=?, brand=?, model=?,
            purchase_date=?, purchase_price=?, depreciation_method=?, useful_life=?, residual_value=?,
            current_value=?, location=?, responsible_person=?, status=?, department=?, remark=? WHERE id=?''', (
            get_form('asset_code'), get_form('asset_name'), get_form('asset_type'),
            get_form('brand'), get_form('model'), get_form('purchase_date'), purchase_price,
            get_form('depreciation_method'), useful_life, residual_value, current_value,
            get_form('location'), get_form('responsible_person'), get_form('status'),
            get_form('department'), get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('固定资产已更新。', 'success')
        return redirect(url_for('fixed_asset_list'))
    conn.close()
    return render_template('assets/asset_form.html', item=item)


@app.route('/assets/<int:id>/delete')
@login_required
@admin_required
def fixed_asset_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM fixed_assets WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('固定资产已删除。', 'info')
    return redirect(url_for('fixed_asset_list'))


@app.route('/assets/depreciation')
@login_required
@admin_required
def asset_depreciation_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM asset_depreciation WHERE asset_name LIKE ? OR asset_code LIKE ? ORDER BY depreciation_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM asset_depreciation ORDER BY depreciation_date DESC').fetchall()
    conn.close()
    return render_template('assets/depreciation_list.html', items=items, keyword=keyword)


@app.route('/assets/depreciation/add', methods=['GET', 'POST'])
@login_required
@admin_required
def asset_depreciation_add():
    conn = db_model.get_conn()
    assets = conn.execute('SELECT id, asset_code, asset_name, purchase_price, residual_value, useful_life, current_value FROM fixed_assets').fetchall()
    if request.method == 'POST':
        asset_id = get_int('asset_id')
        asset = conn.execute('SELECT asset_code, asset_name, purchase_price, residual_value, useful_life, current_value FROM fixed_assets WHERE id=?', (asset_id,)).fetchone()
        
        if asset:
            monthly_depreciation = (asset['purchase_price'] - asset['residual_value']) / (asset['useful_life'] * 12)
            accumulated_depreciation = float(get_form('accumulated_depreciation', '0')) + monthly_depreciation
            book_value = asset['purchase_price'] - accumulated_depreciation
            
            conn.execute('''INSERT INTO asset_depreciation (
                asset_id, asset_code, asset_name, depreciation_date, depreciation_amount,
                accumulated_depreciation, book_value, remark)
                VALUES (?,?,?,?,?,?,?,?)''', (
                asset_id, asset['asset_code'], asset['asset_name'], get_form('depreciation_date'),
                monthly_depreciation, accumulated_depreciation, book_value, get_form('remark')))
            
            conn.execute('UPDATE fixed_assets SET current_value=? WHERE id=?', (book_value, asset_id))
        conn.commit()
        conn.close()
        flash('折旧记录已添加。', 'success')
        return redirect(url_for('asset_depreciation_list'))
    conn.close()
    return render_template('assets/depreciation_form.html', assets=assets)


@app.route('/assets/depreciation/<int:id>/delete')
@login_required
@admin_required
def asset_depreciation_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM asset_depreciation WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('折旧记录已删除。', 'info')
    return redirect(url_for('asset_depreciation_list'))


@app.route('/assets/maintenance')
@login_required
@admin_required
def asset_maintenance_list():
    keyword = request.args.get('q', '')
    conn = db_model.get_conn()
    if keyword:
        items = conn.execute("SELECT * FROM asset_maintenance WHERE asset_name LIKE ? OR asset_code LIKE ? ORDER BY maintenance_date DESC",
                             ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
    else:
        items = conn.execute('SELECT * FROM asset_maintenance ORDER BY maintenance_date DESC').fetchall()
    conn.close()
    return render_template('assets/maintenance_list.html', items=items, keyword=keyword)


@app.route('/assets/maintenance/add', methods=['GET', 'POST'])
@login_required
@admin_required
def asset_maintenance_add():
    conn = db_model.get_conn()
    assets = conn.execute('SELECT id, asset_code, asset_name FROM fixed_assets').fetchall()
    if request.method == 'POST':
        asset_id = get_int('asset_id')
        asset = conn.execute('SELECT asset_code, asset_name FROM fixed_assets WHERE id=?', (asset_id,)).fetchone()
        
        if asset:
            conn.execute('''INSERT INTO asset_maintenance (
                asset_id, asset_code, asset_name, maintenance_date, maintenance_type,
                maintenance_cost, description, maintenance_company, status, remark)
                VALUES (?,?,?,?,?,?,?,?,?,?)''', (
                asset_id, asset['asset_code'], asset['asset_name'], get_form('maintenance_date'),
                get_form('maintenance_type'), get_float('maintenance_cost'),
                get_form('description'), get_form('maintenance_company'),
                get_form('status'), get_form('remark')))
        conn.commit()
        conn.close()
        flash('维修记录已添加。', 'success')
        return redirect(url_for('asset_maintenance_list'))
    conn.close()
    return render_template('assets/maintenance_form.html', assets=assets)


@app.route('/assets/maintenance/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def asset_maintenance_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM asset_maintenance WHERE id=?', (id,)).fetchone()
    assets = conn.execute('SELECT id, asset_code, asset_name FROM fixed_assets').fetchall()
    if request.method == 'POST':
        conn.execute('''UPDATE asset_maintenance SET maintenance_date=?, maintenance_type=?,
            maintenance_cost=?, description=?, maintenance_company=?, status=?, remark=? WHERE id=?''', (
            get_form('maintenance_date'), get_form('maintenance_type'), get_float('maintenance_cost'),
            get_form('description'), get_form('maintenance_company'), get_form('status'),
            get_form('remark'), id))
        conn.commit()
        conn.close()
        flash('维修记录已更新。', 'success')
        return redirect(url_for('asset_maintenance_list'))
    conn.close()
    return render_template('assets/maintenance_form.html', item=item, assets=assets)


@app.route('/assets/maintenance/<int:id>/delete')
@login_required
@admin_required
def asset_maintenance_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM asset_maintenance WHERE id=?', (id,))
    conn.commit()
    conn.close()
    flash('维修记录已删除。', 'info')
    return redirect(url_for('asset_maintenance_list'))


# ============================================================
# 工作流设计器
# ============================================================
@app.route('/workflow/designer')
@login_required
@admin_required
def workflow_designer():
    return render_template('workflow_designer.html')


# ============================================================
# 报表自定义
# ============================================================
@app.route('/report/builder')
@login_required
@admin_required
def report_builder():
    return render_template('report_builder.html')


# ============================================================
# 数据导入
# ============================================================
@app.route('/data/import')
@login_required
@admin_required
def data_import_page():
    return render_template('data_import.html')


# ============================================================
# 管理功能（备份/调度/导入验证）已迁移至 blueprints/admin_bp.py
# ============================================================


if __name__ == '__main__':
    db_model.init_db()
    # 初始化定时任务调度器
    from scheduler import init_scheduler
    init_scheduler(app)
    print("=" * 50)
    print("  智臻管理平台启动中...")
    print("  访问地址: http://127.0.0.1:5000")
    print("  DEBUG模式:", "开启" if app.config['DEBUG'] else "关闭")
    print("=" * 50)
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)
