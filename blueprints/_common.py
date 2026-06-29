"""
共享工具模块 - 为各个蓝图提供通用的装饰器、辅助函数和数据库访问
"""
import re
import html
from datetime import datetime
from functools import wraps
from flask import session, request, redirect, url_for, flash, g
import models as db_model


# ================ 装饰器 ================

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrap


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


# ================ 用户相关 ================

def current_user():
    if 'user_id' not in session:
        return None
    if 'current_user' not in g:
        conn = db_model.get_conn()
        try:
            g.current_user = conn.execute(
                'SELECT * FROM users WHERE id=?', (session['user_id'],)
            ).fetchone()
        finally:
            conn.close()
    return g.current_user


def is_admin():
    user = current_user()
    return user and user['user_type'] == 'admin'


# ================ 表单辅助函数 ================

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


# ================ 分页 ================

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
