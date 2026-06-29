"""
日志审计模块
提供操作日志和安全日志的统一管理
"""
import os
import json
import logging
from datetime import datetime
from functools import wraps


LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)


_operation_logger = None
_security_logger = None


def _get_operation_logger():
    global _operation_logger
    if _operation_logger is None:
        _operation_logger = logging.getLogger('audit.operation')
        _operation_logger.setLevel(logging.INFO)
        if not _operation_logger.handlers:
            handler = logging.FileHandler(
                os.path.join(LOG_DIR, 'audit_operation.log'),
                encoding='utf-8'
            )
            handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
            _operation_logger.addHandler(handler)
    return _operation_logger


def _get_security_logger():
    global _security_logger
    if _security_logger is None:
        _security_logger = logging.getLogger('audit.security')
        _security_logger.setLevel(logging.WARNING)
        if not _security_logger.handlers:
            handler = logging.FileHandler(
                os.path.join(LOG_DIR, 'audit_security.log'),
                encoding='utf-8'
            )
            handler.setFormatter(logging.Formatter('%(asctime)s | %(levelname)s | %(message)s'))
            _security_logger.addHandler(handler)
    return _security_logger


class AuditLog:
    """审计日志记录器"""

    @staticmethod
    def operation(user_id, username, action, resource_type, resource_id=None, details=None, ip=None):
        """
        记录操作日志

        Args:
            user_id: 用户ID
            username: 用户名
            action: 操作类型 (create/update/delete/view/export/import/login/logout)
            resource_type: 资源类型 (salary/employee/department/user...)
            resource_id: 资源ID
            details: 操作详情 dict
            ip: 客户端IP
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'username': username,
            'action': action,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'ip': ip,
            'details': details or {},
        }
        _get_operation_logger().info(json.dumps(log_entry, ensure_ascii=False))

    @staticmethod
    def security(event_type, ip, user_id=None, username=None, details=None, level='WARNING'):
        """
        记录安全事件

        Args:
            event_type: 事件类型
                - login_success: 登录成功
                - login_failed: 登录失败
                - brute_force: 暴力破解
                - ip_blocked: IP被封禁
                - permission_denied: 权限拒绝
                - file_upload_dangerous: 危险文件上传
                - rate_limit_exceeded: 频率限制触发
                - csrf_failed: CSRF验证失败
            ip: 客户端IP
            user_id: 用户ID
            username: 用户名
            details: 事件详情 dict
            level: 日志级别 WARNING/ERROR/INFO
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'ip': ip,
            'user_id': user_id,
            'username': username,
            'details': details or {},
        }

        logger = _get_security_logger()
        if level == 'ERROR':
            logger.error(json.dumps(log_entry, ensure_ascii=False))
        elif level == 'WARNING':
            logger.warning(json.dumps(log_entry, ensure_ascii=False))
        else:
            logger.info(json.dumps(log_entry, ensure_ascii=False))

    @staticmethod
    def login_success(user_id, username, ip):
        """记录登录成功"""
        AuditLog.operation(user_id, username, 'login', 'auth', ip=ip)
        AuditLog.security('login_success', ip, user_id, username, level='INFO')

    @staticmethod
    def login_failed(username, ip, reason='密码错误'):
        """记录登录失败"""
        AuditLog.security('login_failed', ip, username=username,
                          details={'reason': reason})

    @staticmethod
    def brute_force_detected(ip, username=None, attempts=0):
        """记录暴力破解"""
        AuditLog.security('brute_force', ip, username=username,
                          details={'attempts': attempts}, level='ERROR')

    @staticmethod
    def ip_blocked(ip, reason, duration=3600):
        """记录IP封禁"""
        AuditLog.security('ip_blocked', ip,
                          details={'reason': reason, 'duration': duration},
                          level='ERROR')

    @staticmethod
    def permission_denied(user_id, username, ip, resource_type, resource_id=None):
        """记录权限拒绝"""
        AuditLog.security('permission_denied', ip, user_id, username,
                          details={'resource_type': resource_type, 'resource_id': resource_id})

    @staticmethod
    def file_upload_blocked(username, ip, filename, reason):
        """记录危险文件上传"""
        AuditLog.security('file_upload_dangerous', ip, username=username,
                          details={'filename': filename, 'reason': reason},
                          level='ERROR')


def audit_operation(action, resource_type):
    """
    操作审计装饰器

    用法:
        @audit_operation('update', 'salary')
        def update_salary(salary_id):
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            from flask import session, request
            user_id = session.get('user_id')
            username = session.get('username')
            ip = request.remote_addr

            resource_id = args[0] if args else kwargs.get('id') or kwargs.get('salary_id')

            result = func(*args, **kwargs)

            AuditLog.operation(
                user_id, username, action, resource_type,
                resource_id=resource_id, ip=ip
            )

            return result
        return wrapper
    return decorator
