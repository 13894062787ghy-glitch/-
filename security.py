"""
安全模块 - 集中管理CSRF防护、登录限制、操作日志、审计跟踪
"""
import os
import time
import json
import functools
import hashlib
import secrets
from datetime import datetime, timedelta
from flask import session, request, current_app, g, flash, redirect, url_for, abort, render_template
import models


# ================ CSRF 防护 ================
class CSRFProtect:
    """CSRF令牌生成和验证"""

    TOKEN_KEY = '_csrf_token'
    TOKEN_HEADER = 'X-CSRF-Token'
    TIME_KEY = '_csrf_token_time'
    EXPIRE = 7200  # 2小时

    def init_app(self, app):
        self.app = app

        @app.before_request
        def csrf_protect():
            # 静态资源、GET/HEAD/OPTIONS 请求不需要验证
            if request.method in ('GET', 'HEAD', 'OPTIONS'):
                return None

            # 跳过登录登出路径
            if request.path in ('/login', '/logout'):
                return None

            # API端点：GET/HEAD/OPTIONS 放行，其他方法需 CSRF Token 或自定义 Header
            if request.path.startswith('/api/'):
                if request.method in ('GET', 'HEAD', 'OPTIONS'):
                    return None
                # POST/PUT/DELETE 需要 CSRF Token
                token = None
                token = request.headers.get(self.TOKEN_HEADER)
                if not token:
                    if request.is_json:
                        data = request.get_json(silent=True) or {}
                        token = data.get('csrf_token')
                    else:
                        token = request.form.get('csrf_token')
                if not self.validate_token(token):
                    return {'error': 'CSRF token invalid', 'code': 403}, 403
                return None

            # 跳过webhook
            if request.path.startswith('/api/webhook'):
                return None

            token = None
            # 优先从Header获取
            token = request.headers.get(self.TOKEN_HEADER)
            # 否则从表单/JSON获取
            if not token:
                if request.is_json:
                    data = request.get_json(silent=True) or {}
                    token = data.get('csrf_token')
                else:
                    token = request.form.get('csrf_token')

            if not self.validate_token(token):
                if request.is_json or request.path.startswith('/api/'):
                    return {'error': 'CSRF token invalid', 'code': 403}, 403
                flash('安全令牌验证失败，请刷新页面后重试', 'danger')
                return redirect(request.referrer or url_for('login'))

        @app.context_processor
        def inject_csrf_token():
            return {'csrf_token': self.generate_token}

    def generate_token(self):
        """生成新的CSRF令牌"""
        if self.TOKEN_KEY not in session:
            session[self.TOKEN_KEY] = secrets.token_urlsafe(32)
            session[self.TIME_KEY] = time.time()
        return session[self.TOKEN_KEY]

    def validate_token(self, token):
        """验证CSRF令牌"""
        if not token:
            return False
        session_token = session.get(self.TOKEN_KEY)
        if not session_token:
            return False
        # 验证时间
        token_time = session.get(self.TIME_KEY, 0)
        if time.time() - token_time > self.EXPIRE:
            return False
        # 使用 constant-time 比较防止时序攻击
        return secrets.compare_digest(str(token), str(session_token))


csrf = CSRFProtect()


# ================ 登录失败限制 ================
class LoginThrottle:
    """登录失败限制器，防止暴力破解"""

    MAX_ATTEMPTS = 5  # 最大尝试次数
    LOCKOUT_DURATION = 900  # 锁定时长 15分钟
    ATTEMPT_WINDOW = 600  # 计数窗口 10分钟

    def __init__(self):
        self._attempts = {}  # {key: {'count': int, 'lockout_until': float, 'last_attempt': float}}

    def _get_key(self, username, ip):
        return f"{username.lower()}|{ip}"

    def is_locked(self, username, ip):
        """检查账号是否被锁定"""
        key = self._get_key(username, ip)
        info = self._attempts.get(key)
        if not info:
            return False, 0
        now = time.time()
        # 超过锁定时间，解除锁定
        if info.get('lockout_until', 0) < now:
            return False, 0
        return True, int(info['lockout_until'] - now)

    def record_failure(self, username, ip):
        """记录登录失败"""
        key = self._get_key(username, ip)
        now = time.time()
        info = self._attempts.get(key, {'count': 0, 'history': []})
        # 清理窗口外的历史记录
        info['history'] = [t for t in info.get('history', []) if now - t < self.ATTEMPT_WINDOW]
        info['history'].append(now)
        info['count'] = len(info['history'])
        info['last_attempt'] = now
        # 达到最大次数则锁定
        if info['count'] >= self.MAX_ATTEMPTS:
            info['lockout_until'] = now + self.LOCKOUT_DURATION
        self._attempts[key] = info
        return self.MAX_ATTEMPTS - info['count']

    def record_success(self, username, ip):
        """登录成功，清除记录"""
        key = self._get_key(username, ip)
        self._attempts.pop(key, None)

    def cleanup(self):
        """定期清理过期记录"""
        now = time.time()
        expired = [k for k, v in self._attempts.items()
                   if v.get('lockout_until', 0) < now and
                   not any(now - t < self.ATTEMPT_WINDOW for t in v.get('history', []))]
        for k in expired:
            del self._attempts[k]


login_throttle = LoginThrottle()


# ================ 操作日志 ================
class OperationLogger:
    """操作日志记录器"""

    @staticmethod
    def log(user_id, username, action, module, detail=None, target_id=None, target_type=None, status='success', ip=None):
        """记录操作日志"""
        try:
            conn = models.get_conn()
            conn.execute('''
                INSERT INTO operation_logs
                (user_id, username, action, module, detail, target_id, target_type, status, ip, user_agent, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id, username, action, module,
                detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False) if detail else None,
                target_id, target_type, status,
                ip or request.remote_addr if request else None,
                request.headers.get('User-Agent', '')[:500] if request else '',
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            # 日志记录失败不应影响主业务
            if current_app:
                current_app.logger.error(f'OperationLogger error: {e}')

    @staticmethod
    def get_logs(user_id=None, module=None, action=None, page=1, per_page=50, start_date=None, end_date=None):
        """查询操作日志"""
        conn = models.get_conn()
        conditions = []
        params = []
        if user_id:
            conditions.append('user_id = ?')
            params.append(user_id)
        if module:
            conditions.append('module = ?')
            params.append(module)
        if action:
            conditions.append('action = ?')
            params.append(action)
        if start_date:
            conditions.append('created_at >= ?')
            params.append(start_date)
        if end_date:
            conditions.append('created_at <= ?')
            params.append(end_date)
        where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
        total = conn.execute(f'SELECT COUNT(*) as c FROM operation_logs {where}', params).fetchone()['c']
        offset = (page - 1) * per_page
        params.extend([per_page, offset])
        rows = conn.execute(f'''
            SELECT * FROM operation_logs {where}
            ORDER BY created_at DESC LIMIT ? OFFSET ?
        ''', params).fetchall()
        conn.close()
        return rows, total


def log_operation(action, module):
    """操作日志装饰器"""
    def decorator(f):
        @functools.wraps(f)
        def wrap(*args, **kwargs):
            user = None
            try:
                if hasattr(g, 'current_user') and g.current_user:
                    user = g.current_user
                else:
                    uid = session.get('user_id')
                    if uid:
                        conn = models.get_conn()
                        user = conn.execute('SELECT * FROM users WHERE id=?', (uid,)).fetchone()
                        conn.close()
            except Exception:
                user = None

            try:
                result = f(*args, **kwargs)
                OperationLogger.log(
                    user_id=user['id'] if user else None,
                    username=user['username'] if user else 'anonymous',
                    action=action, module=module, status='success',
                    detail={'args': {k: str(v)[:100] for k, v in kwargs.items()}}
                )
                return result
            except Exception as e:
                OperationLogger.log(
                    user_id=user['id'] if user else None,
                    username=user['username'] if user else 'anonymous',
                    action=action, module=module, status='error',
                    detail={'error': str(e)[:500]}
                )
                raise
        return wrap
    return decorator


# ================ 登录日志 ================
class LoginLogger:
    """登录日志记录器"""

    @staticmethod
    def log(username, status, ip=None, user_agent=None, reason=None):
        """记录登录尝试"""
        try:
            conn = models.get_conn()
            conn.execute('''
                INSERT INTO login_logs (username, status, ip, user_agent, reason, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                username, status,
                ip or (request.remote_addr if request else None),
                (user_agent or request.headers.get('User-Agent', ''))[:500] if request else None,
                reason,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            if current_app:
                current_app.logger.error(f'LoginLogger error: {e}')

    @staticmethod
    def get_recent(limit=100, status=None, username=None):
        """获取最近登录日志"""
        conn = models.get_conn()
        conditions = []
        params = []
        if status:
            conditions.append('status = ?')
            params.append(status)
        if username:
            conditions.append('username = ?')
            params.append(username)
        where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
        rows = conn.execute(f'''
            SELECT * FROM login_logs {where}
            ORDER BY created_at DESC LIMIT ?
        ''', params + [limit]).fetchall()
        conn.close()
        return rows


# ================ 性能监控 ================
class PerformanceMonitor:
    """请求性能监控"""

    @staticmethod
    def init_app(app):
        @app.before_request
        def start_timer():
            g.start_time = time.time()

        @app.after_request
        def log_performance(response):
            if hasattr(g, 'start_time'):
                duration = (time.time() - g.start_time) * 1000  # 毫秒
                # 只记录慢请求
                if duration > 1000:  # 超过1秒
                    try:
                        user_id = session.get('user_id')
                        conn = models.get_conn()
                        conn.execute('''
                            INSERT INTO performance_logs
                            (path, method, status_code, duration_ms, user_id, created_at)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (
                            request.path, request.method, response.status_code,
                            duration, user_id,
                            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        ))
                        conn.commit()
                        conn.close()
                    except Exception:
                        pass
                # 添加响应头
                response.headers['X-Response-Time'] = f'{duration:.2f}ms'
            return response


performance_monitor = PerformanceMonitor()


# ================ 密码强度 ================
def check_password_strength(password):
    """检查密码强度，返回 (是否通过, 提示信息)"""
    if not password or len(password) < 8:
        return False, '密码长度不能少于8个字符'
    if len(password) > 128:
        return False, '密码长度不能超过128个字符'
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)
    types = sum([has_lower, has_upper, has_digit, has_special])
    if types < 2:
        return False, '密码需包含大小写字母、数字、特殊字符中的至少2类'
    return True, '密码强度合格'


# ================ 数据签名 ================
def generate_signature(data, secret_key=None):
    """生成数据签名"""
    if not secret_key:
        secret_key = current_app.config.get('SECRET_KEY', 'default-secret')
    if isinstance(data, dict):
        data = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(f"{data}{secret_key}".encode()).hexdigest()


def verify_signature(data, signature, secret_key=None):
    """验证数据签名"""
    return secrets.compare_digest(generate_signature(data, secret_key), signature)


# ================ Argon2 密码哈希 ================
try:
    from argon2 import PasswordHasher, exceptions
    from argon2.low_level import Type

    _argon2_ph = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        salt_len=16,
        type=Type.ID
    )
    HAS_ARGON2 = True
except ImportError:
    HAS_ARGON2 = False
    _argon2_ph = None


def hash_password_argon2(password):
    """使用 Argon2id 哈希密码"""
    if not HAS_ARGON2:
        from werkzeug.security import generate_password_hash
        return generate_password_hash(password)
    return _argon2_ph.hash(password)


def verify_password_argon2(hashed_password, password):
    """使用 Argon2id 验证密码"""
    if not HAS_ARGON2:
        return False
    try:
        _argon2_ph.verify(hashed_password, password)
        return True
    except exceptions.VerifyMismatchError:
        return False
    except exceptions.VerificationError:
        return False
    except exceptions.InvalidHashError:
        return False


def needs_rehash_argon2(hashed_password):
    """检查密码是否需要重新哈希"""
    if not HAS_ARGON2:
        return False
    try:
        return _argon2_ph.check_needs_rehash(hashed_password)
    except exceptions.InvalidHashError:
        return True


def is_argon2_hash(hashed_password):
    """判断是否是 Argon2 哈希"""
    return isinstance(hashed_password, str) and hashed_password.startswith('$argon2')


def hash_password(password):
    """统一密码哈希函数（优先使用 Argon2）"""
    return hash_password_argon2(password)


def verify_password_compatible(hashed_password, password):
    """
    兼容验证密码（支持 pbkdf2 和 Argon2）
    
    新用户使用 Argon2，旧用户登录时自动升级
    
    Returns:
        True: 验证成功（不需要升级）
        str: 验证成功，返回原密码以便调用方重新哈希升级
        False: 验证失败
    """
    from werkzeug.security import check_password_hash
    
    if is_argon2_hash(hashed_password):
        valid = verify_password_argon2(hashed_password, password)
        if valid and needs_rehash_argon2(hashed_password):
            return password
        return valid
    else:
        valid = check_password_hash(hashed_password, password)
        if valid:
            return password
        return False
