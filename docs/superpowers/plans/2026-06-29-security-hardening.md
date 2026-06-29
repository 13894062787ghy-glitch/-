# 安全加固子系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现 Argon2 密码哈希、文件上传安全验证、API 频率限制、日志审计系统

**Architecture:** 升级 security.py 密码算法，新增 file_validator.py 文件验证，使用 Flask-Limiter 实现频率限制，新增 audit.py 日志审计

**Tech Stack:** argon2-cffi、Flask-Limiter、python-magic

---

## 文件结构

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 添加安全依赖 |
| `security.py` | 修改 | 升级密码哈希算法 |
| `file_validator.py` | 创建 | 文件上传安全验证 |
| `audit.py` | 创建 | 操作日志审计模块 |
| `app.py` | 修改 | 集成频率限制和审计 |
| `utils.py` | 修改 | 文件上传验证 |

---

## Task 1: 安装安全依赖

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: 添加安全依赖到 requirements.txt**

```txt
# requirements.txt 在末尾添加

# 安全加固依赖
argon2-cffi==23.1.0
Flask-Limiter==3.5.0
python-magic-bin==0.4.14
```

- [ ] **Step 2: 安装依赖**

```bash
pip install argon2-cffi Flask-Limiter python-magic-bin
```

- [ ] **Step 3: 提交依赖更新**

```bash
git add requirements.txt
git commit -m "feat: 添加安全加固依赖"
```

---

## Task 2: 升级密码哈希算法

**Files:**
- Modify: `security.py`

- [ ] **Step 1: 在 security.py 添加 Argon2 导入**

```python
# security.py 在开头添加

from argon2 import PasswordHasher, exceptions
from argon2.low_level import Type

# Argon2 密码哈希器
argon2_ph = PasswordHasher(
    time_cost=3,
    memory_cost=65536,  # 64MB
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID  # Argon2id
)
```

- [ ] **Step 2: 创建 Argon2 哈希函数**

```python
# security.py 添加新函数

def hash_password_argon2(password):
    """使用 Argon2id 哈希密码"""
    return argon2_ph.hash(password)


def verify_password_argon2(hashed_password, password):
    """使用 Argon2id 验证密码"""
    try:
        argon2_ph.verify(hashed_password, password)
        return True
    except exceptions.VerifyMismatchError:
        return False
    except exceptions.VerificationError:
        return False
    except exceptions.InvalidHashError:
        return False


def needs_rehash_argon2(hashed_password):
    """检查密码是否需要重新哈希"""
    try:
        return argon2_ph.check_needs_rehash(hashed_password)
    except exceptions.InvalidHashError:
        return True


def is_argon2_hash(hashed_password):
    """判断是否是 Argon2 哈希"""
    return hashed_password.startswith('$argon2')
```

- [ ] **Step 3: 创建兼容的密码验证函数**

```python
# security.py 替换/添加统一验证函数

def verify_password_compatible(hashed_password, password):
    """
    兼容验证密码（支持 pbkdf2 和 Argon2）
    
    新用户使用 Argon2，旧用户登录时自动升级
    """
    # 判断哈希类型
    if is_argon2_hash(hashed_password):
        # Argon2 验证
        valid = verify_password_argon2(hashed_password, password)
        
        # 检查是否需要重新哈希
        if valid and needs_rehash_argon2(hashed_password):
            return password  # 返回密码，让调用方重新哈希
        
        return valid
    else:
        # pbkdf2 验证（旧格式）
        valid = verify_password(hashed_password, password)  # 原函数
        
        # 如果验证成功，返回密码以便升级
        if valid:
            return password
        
        return False


def hash_password_new(password):
    """新密码使用 Argon2 哈希"""
    return hash_password_argon2(password)
```

- [ ] **Step 4: 提交密码哈希升级**

```bash
git add security.py
git commit -m "feat: 升级密码哈希算法到 Argon2id"
```

---

## Task 3: 创建文件上传验证模块

**Files:**
- Create: `file_validator.py`

- [ ] **Step 1: 创建 file_validator.py**

```python
# file_validator.py
"""
文件上传安全验证模块
"""
import os
import magic
from werkzeug.exceptions import BadRequest


# 允许的文件扩展名（按类别）
ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'svg'],
    'document': ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'rtf'],
    'data': ['csv', 'json', 'xml', 'yaml', 'yml'],
    'archive': ['zip', 'rar', '7z', 'tar', 'gz'],
}

# 允许的 MIME 类型
ALLOWED_MIME_TYPES = {
    # 图片
    'image/jpeg', 'image/png', 'image/gif', 'image/webp', 'image/bmp', 
    'image/svg+xml',
    # 文档
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'text/plain', 'application/rtf',
    # 数据
    'text/csv', 'application/json', 'application/xml', 'text/xml',
    'application/x-yaml', 'text/yaml',
    # 压缩包
    'application/zip', 'application/x-rar-compressed', 'application/x-7z-compressed',
    'application/x-tar', 'application/gzip',
}

# 禁止的危险扩展名
DANGEROUS_EXTENSIONS = [
    'exe', 'bat', 'cmd', 'com', 'msi', 'ps1', 'vbs', 'js', 'jar',
    'sh', 'bash', 'py', 'php', 'asp', 'aspx', 'jsp', 'cgi',
    'dll', 'so', 'dylib', 'scr', 'pif', 'app', 'deb', 'rpm',
]


class FileValidator:
    """文件验证器"""
    
    def __init__(self, allowed_categories=None):
        """
        初始化验证器
        
        Args:
            allowed_categories: 允许的文件类别列表，如 ['image', 'document']
        """
        self.allowed_categories = allowed_categories or list(ALLOWED_EXTENSIONS.keys())
        self.allowed_exts = self._build_allowed_extensions()
    
    def _build_allowed_extensions(self):
        """构建允许的扩展名列表"""
        exts = []
        for cat in self.allowed_categories:
            exts.extend(ALLOWED_EXTENSIONS.get(cat, []))
        return exts
    
    def validate_extension(self, filename):
        """验证文件扩展名"""
        if not filename:
            raise BadRequest("文件名不能为空")
        
        # 获取扩展名
        ext = os.path.splitext(filename)[1].lower().lstrip('.')
        
        # 检查危险扩展名
        if ext in DANGEROUS_EXTENSIONS:
            raise BadRequest(f"禁止上传可执行文件: {ext}")
        
        # 检查允许列表
        if ext not in self.allowed_exts:
            raise BadRequest(
                f"不允许的文件扩展名: {ext}。"
                f"允许: {', '.join(self.allowed_exts)}"
            )
        
        return ext
    
    def validate_mime_type(self, file_path):
        """验证文件 MIME 类型"""
        try:
            mime_type = magic.from_file(file_path, mime=True)
        except Exception as e:
            raise BadRequest(f"无法检测文件类型: {e}")
        
        if mime_type not in ALLOWED_MIME_TYPES:
            raise BadRequest(
                f"不允许的文件类型: {mime_type}。"
                f"文件内容与扩展名不符，可能是伪装文件。"
            )
        
        return mime_type
    
    def validate_file(self, file_obj, filename):
        """
        完整验证文件
        
        Args:
            file_obj: Flask 上传的文件对象
            filename: 文件名
        
        Returns:
            dict: {ext, mime_type, valid}
        """
        # 1. 验证扩展名
        ext = self.validate_extension(filename)
        
        # 2. 保存临时文件检测 MIME
        temp_path = None
        try:
            # 保存到临时位置
            import tempfile
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"upload_check_{os.getpid()}_{filename}")
            file_obj.save(temp_path)
            
            # 验证 MIME
            mime_type = self.validate_mime_type(temp_path)
            
            return {
                'ext': ext,
                'mime_type': mime_type,
                'valid': True,
                'temp_path': temp_path
            }
        except BadRequest:
            # 清理临时文件
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            raise
    
    def cleanup(self, temp_path):
        """清理临时文件"""
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


def create_validator(categories):
    """创建文件验证器"""
    return FileValidator(allowed_categories=categories)
```

- [ ] **Step 2: 提交文件验证模块**

```bash
git add file_validator.py
git commit -m "feat: 创建文件上传安全验证模块"
```

---

## Task 4: 创建日志审计模块

**Files:**
- Create: `audit.py`

- [ ] **Step 1: 创建 audit.py**

```python
# audit.py
"""
日志审计模块
"""
import os
import json
import logging
from datetime import datetime
from functools import wraps

from config import config


# 日志目录
LOG_DIR = 'logs'
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)


# 操作日志配置
operation_logger = logging.getLogger('operation')
operation_logger.setLevel(logging.INFO)
operation_handler = logging.FileHandler(
    os.path.join(LOG_DIR, 'operation.log'),
    encoding='utf-8'
)
operation_handler.setFormatter(logging.Formatter(
    '%(asctime)s | %(levelname)s | %(message)s'
))
operation_logger.addHandler(operation_handler)


# 安全日志配置
security_logger = logging.getLogger('security')
security_logger.setLevel(logging.WARNING)
security_handler = logging.FileHandler(
    os.path.join(LOG_DIR, 'security.log'),
    encoding='utf-8'
)
security_handler.setFormatter(logging.Formatter(
    '%(asctime)s | %(levelname)s | %(message)s'
))
security_logger.addHandler(security_handler)


class AuditLog:
    """审计日志记录器"""
    
    @staticmethod
    def operation(user_id, action, resource_type, resource_id, details=None):
        """
        记录操作日志
        
        Args:
            user_id: 用户ID
            action: 操作类型 (create/update/delete/view/export/import)
            resource_type: 资源类型 (salary/employee/department...)
            resource_id: 资源ID
            details: 操作详情
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'action': action,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'details': details
        }
        operation_logger.info(json.dumps(log_entry, ensure_ascii=False))
    
    @staticmethod
    def security(event_type, ip, user_id=None, details=None, level='WARNING'):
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
            ip: 客户端IP
            user_id: 用户ID（可选）
            details: 事件详情
            level: 日志级别
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'ip': ip,
            'user_id': user_id,
            'details': details
        }
        
        if level == 'ERROR':
            security_logger.error(json.dumps(log_entry, ensure_ascii=False))
        elif level == 'WARNING':
            security_logger.warning(json.dumps(log_entry, ensure_ascii=False))
        else:
            security_logger.info(json.dumps(log_entry, ensure_ascii=False))
    
    @staticmethod
    def login_success(user_id, username, ip):
        """记录登录成功"""
        AuditLog.security(
            'login_success', ip, user_id,
            {'username': username}
        )
    
    @staticmethod
    def login_failed(username, ip, reason):
        """记录登录失败"""
        AuditLog.security(
            'login_failed', ip,
            details={'username': username, 'reason': reason}
        )
    
    @staticmethod
    def brute_force_detected(ip, username, attempts):
        """记录暴力破解"""
        AuditLog.security(
            'brute_force', ip,
            details={'username': username, 'attempts': attempts},
            level='ERROR'
        )
    
    @staticmethod
    def ip_blocked(ip, reason, duration):
        """记录IP封禁"""
        AuditLog.security(
            'ip_blocked', ip,
            details={'reason': reason, 'duration': duration},
            level='ERROR'
        )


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
            # 从 session 获取用户ID
            from flask import session, request
            user_id = session.get('user_id')
            ip = request.remote_addr
            
            # 获取资源ID（假设第一个参数）
            resource_id = args[0] if args else kwargs.get('id')
            
            # 执行操作
            result = func(*args, **kwargs)
            
            # 记录日志
            AuditLog.operation(
                user_id, action, resource_type, resource_id,
                {'ip': ip}
            )
            
            return result
        return wrapper
    return decorator
```

- [ ] **Step 2: 提交审计模块**

```bash
git add audit.py
git commit -m "feat: 创建日志审计模块"
```

---

## Task 5: 实现 API 频率限制

**Files:**
- Modify: `app.py`

- [ ] **Step 1: 在 app.py 添加 Flask-Limiter 导入和配置**

```python
# app.py 在开头添加

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from audit import AuditLog

# 频率限制器
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    storage_uri=config.REDIS_URL if config.REDIS_ENABLED else "memory://",
    default_limits=["200 per minute"],
    strategy="fixed-window"
)

# IP 黑名单存储（使用 Redis 或内存）
if config.REDIS_ENABLED:
    from cache import get_redis
    redis_client = get_redis()
else:
    ip_blacklist = set()
```

- [ ] **Step 2: 创建 IP 黑名单管理函数**

```python
# app.py 添加 IP 黑名单管理

BLACKLIST_KEY = "ip_blacklist"
BLACKLIST_REASON_KEY = "blacklist_reason:{ip}"


def is_ip_blacklisted(ip):
    """检查 IP 是否在黑名单"""
    if config.REDIS_ENABLED and redis_client:
        return redis_client.sismember(BLACKLIST_KEY, ip)
    else:
        return ip in ip_blacklist


def add_ip_to_blacklist(ip, reason, duration=3600):
    """添加 IP 到黑名单"""
    if config.REDIS_ENABLED and redis_client:
        redis_client.sadd(BLACKLIST_KEY, ip)
        redis_client.setex(
            BLACKLIST_REASON_KEY.format(ip=ip),
            duration,
            json.dumps({'reason': reason, 'time': datetime.now().isoformat()})
        )
        # 设置过期时间（整个黑名单定期清理）
        redis_client.expire(BLACKLIST_KEY, duration)
    else:
        ip_blacklist.add(ip)
    
    # 记录审计日志
    AuditLog.ip_blocked(ip, reason, duration)


def remove_ip_from_blacklist(ip):
    """从黑名单移除 IP"""
    if config.REDIS_ENABLED and redis_client:
        redis_client.srem(BLACKLIST_KEY, ip)
        redis_client.delete(BLACKLIST_REASON_KEY.format(ip=ip))
    else:
        ip_blacklist.discard(ip)


def get_blacklist_reason(ip):
    """获取黑名单原因"""
    if config.REDIS_ENABLED and redis_client:
        data = redis_client.get(BLACKLIST_REASON_KEY.format(ip=ip))
        if data:
            return json.loads(data)
    return None
```

- [ ] **Step 3: 添加黑名单检查中间件**

```python
# app.py 添加 before_request 钩子

@app.before_request
def check_ip_blacklist():
    """检查 IP 黑名单"""
    ip = get_remote_address()
    
    if is_ip_blacklisted(ip):
        reason = get_blacklist_reason(ip)
        AuditLog.security(
            'permission_denied', ip,
            details={'reason': 'IP in blacklist', 'block_reason': reason}
        )
        abort(403, "您的 IP 已被封禁，请联系管理员")
```

- [ ] **Step 4: 对敏感接口添加频率限制**

```python
# app.py 修改登录路由添加限制

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")  # 登录限制：每分钟5次
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        ip = get_remote_address()
        
        # ... 登录验证逻辑 ...
        
        if not valid:
            # 记录失败
            AuditLog.login_failed(username, ip, "密码错误")
            
            # 检查是否触发暴力破解（连续失败5次）
            # 可以结合 Redis 记录失败次数
            failed_key = f"login_failed:{ip}"
            if redis_client:
                failed_count = redis_client.get(failed_key)
                if failed_count and int(failed_count) >= 5:
                    add_ip_to_blacklist(ip, "暴力破解", duration=3600)
                    AuditLog.brute_force_detected(ip, username, int(failed_count))
                else:
                    redis_client.incr(failed_key)
                    redis_client.expire(failed_key, 300)  # 5分钟过期
            
            flash('用户名或密码错误', 'error')
            return redirect(url_for('login'))
        
        # 登录成功，清除失败记录
        if redis_client:
            redis_client.delete(f"login_failed:{ip}")
        
        AuditLog.login_success(user['id'], username, ip)
        # ...


@app.route('/api/search')
@limiter.limit("30 per minute")  # 搜索限制：每分钟30次
def api_search():
    # ...


@app.route('/salary/export')
@limiter.limit("10 per minute")  # 导出限制：每分钟10次
def salary_export():
    # ...
```

- [ ] **Step 5: 提交频率限制实现**

```bash
git add app.py
git commit -m "feat: 实现 API 频率限制和 IP 黑名单"
```

---

## Task 6: 集成文件上传验证

**Files:**
- Modify: `utils.py`

- [ ] **Step 1: 在 utils.py 添加导入**

```python
# utils.py 在开头添加

from file_validator import FileValidator, create_validator
from audit import AuditLog
```

- [ ] **Step 2: 修改文件上传函数添加验证**

找到文件上传处理函数（如有），修改为：

```python
# utils.py 修改上传处理

def handle_file_upload(file_obj, filename, allowed_categories=None):
    """
    安全处理文件上传
    
    Args:
        file_obj: Flask 文件对象
        filename: 文件名
        allowed_categories: 允许的文件类别
    
    Returns:
        dict: {success, saved_path, error}
    """
    ip = request.remote_addr
    
    try:
        # 创建验证器
        validator = create_validator(allowed_categories or ['image', 'document', 'data'])
        
        # 验证文件
        result = validator.validate_file(file_obj, filename)
        
        # 生成安全的保存路径
        safe_filename = secure_filename(filename)
        upload_dir = os.path.join('uploads', datetime.now().strftime('%Y/%m'))
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
        
        saved_path = os.path.join(upload_dir, safe_filename)
        
        # 移动文件（如果验证时保存了临时文件）
        if result.get('temp_path'):
            import shutil
            shutil.move(result['temp_path'], saved_path)
        else:
            file_obj.save(saved_path)
        
        return {
            'success': True,
            'saved_path': saved_path,
            'ext': result['ext'],
            'mime_type': result['mime_type']
        }
    
    except BadRequest as e:
        # 记录安全事件
        AuditLog.security(
            'file_upload_dangerous', ip,
            details={'filename': filename, 'error': str(e)}
        )
        
        return {
            'success': False,
            'error': str(e.description)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': f"上传失败: {str(e)}"
        }
```

- [ ] **Step 3: 提交文件上传验证集成**

```bash
git add utils.py
git commit -m "feat: 集成文件上传安全验证"
```

---

## Task 7: 测试验证安全加固

**Files:**
- Create: `tests/test_security.py`

- [ ] **Step 1: 创建安全测试脚本**

```python
# tests/test_security.py
"""
安全加固测试
"""
import os
os.environ['DB_TYPE'] = 'sqlite'

from security import (
    hash_password_new, verify_password_compatible, is_argon2_hash
)
from file_validator import FileValidator, DANGEROUS_EXTENSIONS
from audit import AuditLog


def test_argon2_password():
    """测试 Argon2 密码哈希"""
    print("测试 Argon2 密码哈希...")
    
    password = "test_password_123"
    
    # 生成哈希
    hashed = hash_password_new(password)
    print(f"  生成的哈希: {hashed[:30]}...")
    
    # 检查格式
    assert is_argon2_hash(hashed), "不是 Argon2 哈希格式"
    assert hashed.startswith('$argon2id'), "不是 Argon2id"
    
    # 验证密码
    assert verify_password_compatible(hashed, password), "密码验证失败"
    assert not verify_password_compatible(hashed, "wrong_password"), "错误密码不应该通过"
    
    print("  ✓ Argon2 密码哈希测试通过")


def test_file_validator():
    """测试文件验证"""
    print("测试文件上传验证...")
    
    validator = FileValidator(['image', 'document'])
    
    # 测试正常扩展名
    assert validator.validate_extension('test.jpg') == 'jpg'
    assert validator.validate_extension('report.pdf') == 'pdf'
    
    # 测试危险扩展名
    try:
        validator.validate_extension('malware.exe')
        assert False, "应该拒绝 exe 文件"
    except Exception as e:
        assert '禁止上传可执行文件' in str(e)
        print(f"  ✓ 正确拒绝危险文件: {e}")
    
    # 测试不允许的扩展名
    try:
        validator.validate_extension('script.py')
        assert False, "应该拒绝 py 文件"
    except Exception as e:
        assert '不允许的文件扩展名' in str(e)
        print(f"  ✓ 正确拒绝不允许文件: {e}")
    
    print("  ✓ 文件验证测试通过")


def test_audit_log():
    """测试审计日志"""
    print("测试审计日志...")
    
    # 测试操作日志
    AuditLog.operation(
        user_id=1,
        action='create',
        resource_type='salary',
        resource_id=100,
        details={'amount': 5000}
    )
    print("  ✓ 操作日志记录成功")
    
    # 测试安全日志
    AuditLog.security(
        event_type='login_failed',
        ip='192.168.1.100',
        details={'username': 'test'}
    )
    print("  ✓ 安全日志记录成功")


if __name__ == '__main__':
    test_argon2_password()
    test_file_validator()
    test_audit_log()
    print("\n✓ 安全加固测试全部通过")
```

- [ ] **Step 2: 运行安全测试**

```bash
python tests/test_security.py
```

- [ ] **Step 3: 提交测试脚本**

```bash
git add tests/test_security.py
git commit -m "test: 添加安全加固测试"
```

---

## 实施完成检查

- [ ] Argon2 密码哈希正常工作
- [ ] 旧密码兼容验证（pbkdf2 和 Argon2）
- [ ] 文件上传验证拒绝危险文件
- [ ] 频率限制生效（登录限制 5次/分钟）
- [ ] IP 黑名单正常工作
- [ ] 操作日志和审计日志记录正常

---

## 预期效果

| 安全项 | 优化前 | 优化后 |
|--------|--------|--------|
| 密码哈希 | pbkdf2 | Argon2id（抗 GPU 破解） |
| 文件上传 | 无验证 | 扩展名 + MIME 双验证 |
| API 限制 | 无限制 | 分级限制 + IP 黑名单 |
| 日志审计 | 基础日志 | 操作日志 + 安全日志 |
| 暴力破解防护 | 无 | 自动封禁连续失败 IP |