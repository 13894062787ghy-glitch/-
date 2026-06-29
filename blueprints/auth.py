"""
认证蓝图 - 登录、登出、会话管理
"""
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import models as db_model
import security
from security import LoginLogger, OperationLogger, login_throttle
from audit import AuditLog
from blueprints._common import current_user, is_admin

auth_bp = Blueprint('auth', __name__)


def _clear_login_failures(ip):
    """清除登录失败记录"""
    key = f"login_fail:{ip}"
    import cache
    if cache.is_redis_available():
        r = cache._get_redis()
        if r:
            r.delete(key)
    else:
        # 使用 app 级别的计数器
        from flask import current_app
        if hasattr(current_app, '_brute_force_counter'):
            current_app._brute_force_counter.pop(key, None)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        ip = request.remote_addr or '0.0.0.0'

        is_locked, remaining = login_throttle.is_locked(username, ip)
        if is_locked:
            LoginLogger.log(username, 'locked', ip=ip, reason=f'账户已锁定，剩余{remaining}秒')
            flash(f'登录失败次数过多，账户已锁定，请在 {remaining // 60} 分 {remaining % 60} 秒后重试', 'danger')
            return render_template('login.html')

        conn = db_model.get_conn()
        user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        conn.close()

        if user and security.verify_password_compatible(user['password'], password):
            verify_result = security.verify_password_compatible(user['password'], password)
            if isinstance(verify_result, str):
                new_hash = security.hash_password(password)
                conn = db_model.get_conn()
                try:
                    conn.execute("UPDATE users SET password=? WHERE id=?", (new_hash, user['id']))
                    conn.commit()
                finally:
                    conn.close()

            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_type'] = user['user_type']
            session['login_time'] = datetime.now().isoformat()
            login_throttle.record_success(username, ip)
            _clear_login_failures(ip)
            LoginLogger.log(username, 'success', ip=ip)
            OperationLogger.log(user['id'], username, 'login', 'auth', status='success', ip=ip)
            AuditLog.login_success(user['id'], username, ip)
            flash('欢迎回来，' + user['username'], 'success')
            return redirect(url_for('dashboard'))
        else:
            remaining_attempts = login_throttle.record_failure(username, ip)
            LoginLogger.log(username, 'failed', ip=ip, reason='用户名或密码错误')
            AuditLog.login_failed(username, ip, '用户名或密码错误')

            import cache
            fail_count = 0
            key = f"login_fail:{ip}"
            if cache.is_redis_available():
                r = cache._get_redis()
                if r:
                    fail_count = r.incr(key)
                    r.expire(key, 300)
            else:
                from flask import current_app
                if not hasattr(current_app, '_brute_force_counter'):
                    current_app._brute_force_counter = {}
                if key not in current_app._brute_force_counter:
                    current_app._brute_force_counter[key] = {'count': 0, 'time': datetime.now()}
                current_app._brute_force_counter[key]['count'] += 1
                fail_count = current_app._brute_force_counter[key]['count']

            if fail_count >= 5:
                from flask import current_app
                import cache as cache_mod
                if cache_mod.is_redis_available():
                    r = cache_mod._get_redis()
                    if r:
                        r.sadd('ip_blacklist', ip)
                        r.setex(f'blacklist_reason:{ip}', 3600,
                                __import__('json').dumps({'reason': '暴力破解登录', 'time': datetime.now().isoformat()}))
                else:
                    if hasattr(current_app, '_ip_blacklist'):
                        current_app._ip_blacklist.add(ip)
                AuditLog.brute_force_detected(ip, username, fail_count)
                flash('登录失败次数过多，您的 IP 已被封禁1小时', 'danger')
            elif remaining_attempts > 0 and remaining_attempts <= 3:
                flash(f'用户名或密码错误，还可尝试 {remaining_attempts} 次', 'danger')
            elif remaining_attempts <= 0:
                flash('登录失败次数过多，账户已锁定15分钟', 'danger')
            else:
                flash('用户名或密码错误', 'danger')
            return render_template('login.html')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('已退出登录。', 'info')
    return redirect(url_for('auth.login'))
