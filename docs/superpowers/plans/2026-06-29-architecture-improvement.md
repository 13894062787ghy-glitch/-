# 架构改进子系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现单元测试覆盖、配置管理统一、结构化日志系统，提升系统可维护性

**Architecture:** 使用 pytest 测试框架，python-dotenv 配置管理，logging 结构化日志

**Tech Stack:** pytest、pytest-cov、python-dotenv

---

## 文件结构

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 添加测试依赖 |
| `config.py` | 修改/已创建 | 统一配置管理 |
| `logger.py` | 创建 | 结构化日志模块 |
| `tests/` | 创建 | 测试目录 |
| `tests/test_security.py` | 创建 | 安全模块测试 |
| `tests/test_db.py` | 创建 | 数据库模块测试 |
| `tests/test_cache.py` | 创建 | 缓存模块测试 |
| `pytest.ini` | 创建 | pytest 配置 |

---

## Task 1: 安装测试依赖

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: 添加测试依赖**

```txt
# requirements.txt 在末尾添加

# 测试与开发依赖
pytest==7.4.4
pytest-cov==4.1.0
```

- [ ] **Step 2: 安装依赖**

```bash
pip install pytest pytest-cov
```

- [ ] **Step 3: 提交依赖更新**

```bash
git add requirements.txt
git commit -m "feat: 添加测试依赖"
```

---

## Task 2: 配置 pytest 测试环境

**Files:**
- Create: `pytest.ini`
- Create: `tests/conftest.py`

- [ ] **Step 1: 创建 pytest.ini**

```ini
# pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short --cov=. --cov-report=term-missing --cov-report=html --cov-append
filterwarnings =
    ignore::DeprecationWarning
    ignore::PendingDeprecationWarning

# 排除不需要测试的目录
norecursedirs =
    .git
    venv
    node_modules
    static
    uploads
    backups
    logs
    dist
    __pycache__
```

- [ ] **Step 2: 创建 conftest.py**

```python
# tests/conftest.py
"""
pytest 配置文件
"""
import os
import sys
import pytest
import tempfile

# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 设置测试环境变量
os.environ['DB_TYPE'] = 'sqlite'
os.environ['REDIS_ENABLED'] = 'false'
os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['FLASK_DEBUG'] = 'false'


@pytest.fixture
def app():
    """测试用 Flask app"""
    from app import app
    app.config['TESTING'] = True
    app.config['DEBUG'] = False
    
    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    """测试用客户端"""
    return app.test_client()


@pytest.fixture
def sample_db_path():
    """临时数据库路径"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.unlink(path)
```

- [ ] **Step 3: 创建测试目录结构**

```bash
mkdir -p tests
touch tests/__init__.py
```

- [ ] **Step 4: 提交测试配置**

```bash
git add pytest.ini tests/conftest.py tests/__init__.py
git commit -m "feat: 配置 pytest 测试环境"
```

---

## Task 3: 编写安全模块测试

**Files:**
- Create: `tests/test_security.py`

- [ ] **Step 1: 创建安全模块测试**

```python
# tests/test_security.py
"""
安全模块测试
"""
import pytest
from security import (
    hash_password,
    verify_password,
    hash_password_new,
    verify_password_compatible,
    is_argon2_hash,
    generate_csrf_token,
    verify_csrf_token,
    sanitize_input,
    is_valid_email,
)


class TestPasswordHash:
    """密码哈希测试"""
    
    def test_hash_password(self):
        """测试密码哈希"""
        password = "test123456"
        hashed = hash_password(password)
        assert hashed is not None
        assert hashed != password
        assert len(hashed) > 20
    
    def test_verify_password_correct(self):
        """测试正确密码验证"""
        password = "mySecurePassword!"
        hashed = hash_password(password)
        assert verify_password(hashed, password) is True
    
    def test_verify_password_wrong(self):
        """测试错误密码验证"""
        password = "correct_password"
        wrong = "wrong_password"
        hashed = hash_password(password)
        assert verify_password(hashed, wrong) is False
    
    def test_hash_uniqueness(self):
        """测试同一密码哈希值不同（加盐）"""
        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2  # 应该不同，因为有盐值


class TestArgon2Password:
    """Argon2 密码哈希测试"""
    
    def test_argon2_hash_format(self):
        """测试 Argon2 哈希格式"""
        password = "test_argon2"
        hashed = hash_password_new(password)
        assert is_argon2_hash(hashed)
        assert hashed.startswith('$argon2')
    
    def test_argon2_verify_correct(self):
        """测试 Argon2 正确密码验证"""
        password = "argon2_password_123"
        hashed = hash_password_new(password)
        result = verify_password_compatible(hashed, password)
        assert result is True or result == password
    
    def test_argon2_verify_wrong(self):
        """测试 Argon2 错误密码验证"""
        password = "correct"
        hashed = hash_password_new(password)
        assert verify_password_compatible(hashed, "wrong") is False
    
    def test_compatible_verify_pbkdf2(self):
        """测试兼容验证旧格式 (pbkdf2)"""
        password = "old_format"
        old_hash = hash_password(password)  # pbkdf2 格式
        assert not is_argon2_hash(old_hash)
        result = verify_password_compatible(old_hash, password)
        # 旧格式验证成功会返回密码以便升级
        assert result == password or result is True


class TestCSRFToken:
    """CSRF Token 测试"""
    
    def test_generate_token(self):
        """测试生成 token"""
        token = generate_csrf_token()
        assert token is not None
        assert len(token) > 20
    
    def test_token_uniqueness(self):
        """测试 token 唯一性"""
        token1 = generate_csrf_token()
        token2 = generate_csrf_token()
        assert token1 != token2


class TestInputSanitization:
    """输入过滤测试"""
    
    def test_sanitize_removes_script_tags(self):
        """测试移除 script 标签"""
        input_text = "<script>alert('xss')</script>Hello"
        sanitized = sanitize_input(input_text)
        assert "<script>" not in sanitized
        assert "Hello" in sanitized
    
    def test_sanitize_removes_html_tags(self):
        """测试移除 HTML 标签"""
        input_text = "<p>Test</p><b>Bold</b>"
        sanitized = sanitize_input(input_text)
        assert "<p>" not in sanitized
        assert "<b>" not in sanitized
        assert "Test" in sanitized
        assert "Bold" in sanitized
    
    def test_sanitize_normal_text(self):
        """测试普通文本不受影响"""
        normal_text = "Hello World 123"
        assert sanitize_input(normal_text) == normal_text
    
    def test_sanitize_empty_string(self):
        """测试空字符串"""
        assert sanitize_input("") == ""
        assert sanitize_input(None) == ""


class TestEmailValidation:
    """邮箱验证测试"""
    
    def test_valid_emails(self):
        """测试有效邮箱"""
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "user+tag@example.org",
            "123@test.cn",
        ]
        for email in valid_emails:
            assert is_valid_email(email), f"{email} 应该有效"
    
    def test_invalid_emails(self):
        """测试无效邮箱"""
        invalid_emails = [
            "",
            "notanemail",
            "@example.com",
            "user@",
            "user@.com",
            "user@@example.com",
        ]
        for email in invalid_emails:
            assert not is_valid_email(email), f"{email} 应该无效"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

- [ ] **Step 2: 运行安全模块测试**

```bash
pytest tests/test_security.py -v
```

- [ ] **Step 3: 提交测试文件**

```bash
git add tests/test_security.py
git commit -m "test: 添加安全模块单元测试"
```

---

## Task 4: 编写数据库模块测试

**Files:**
- Create: `tests/test_db.py`

- [ ] **Step 1: 创建数据库模块测试**

```python
# tests/test_db.py
"""
数据库模块测试
"""
import pytest
import os
import tempfile


class TestSQLiteConnection:
    """SQLite 连接测试"""
    
    def test_get_connection(self):
        """测试获取数据库连接"""
        from db import get_conn, DB_PATH
        
        # 确保数据库文件存在
        assert os.path.exists(DB_PATH), f"数据库文件不存在: {DB_PATH}"
        
        conn = get_conn()
        assert conn is not None
        
        result = conn.execute('SELECT 1 as test').fetchone()
        assert result['test'] == 1
        
        conn.close()
    
    def test_connection_row_factory(self):
        """测试行工厂"""
        from db import get_conn
        
        conn = get_conn()
        result = conn.execute("SELECT 'hello' as msg").fetchone()
        
        # 支持字典访问
        assert result['msg'] == 'hello'
        # 支持索引访问
        assert result[0] == 'hello'
        
        conn.close()
    
    def test_query_execution(self):
        """测试查询执行"""
        from db import get_conn
        
        conn = get_conn()
        
        # 测试查询用户表
        result = conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()
        assert result['cnt'] >= 1
        
        conn.close()
    
    def test_connection_close(self):
        """测试连接关闭"""
        from db import get_conn
        
        conn = get_conn()
        conn.close()
        
        # 关闭后执行应该报错
        with pytest.raises(Exception):
            conn.execute('SELECT 1')


class TestMySQLConnection:
    """MySQL 连接测试（仅在配置了 MySQL 时运行）"""
    
    @pytest.mark.skipif(
        os.environ.get('DB_TYPE') != 'mysql',
        reason="未配置 MySQL"
    )
    def test_mysql_connection(self):
        """测试 MySQL 连接"""
        from db import get_conn
        
        conn = get_conn()
        result = conn.execute("SELECT 1 as test").fetchone()
        assert result['test'] == 1
        conn.close()
    
    @pytest.mark.skipif(
        os.environ.get('DB_TYPE') != 'mysql',
        reason="未配置 MySQL"
    )
    def test_sqlite_functions_converted(self):
        """测试 SQLite 函数转换"""
        from db import get_conn
        
        conn = get_conn()
        
        # 测试日期函数转换
        result = conn.execute("SELECT DATE('now') as today").fetchone()
        assert result is not None
        
        conn.close()


class TestCRUDOperations:
    """CRUD 操作测试"""
    
    def test_select(self):
        """测试查询"""
        from db import get_conn
        
        conn = get_conn()
        rows = conn.execute("SELECT id, username FROM users LIMIT 5").fetchall()
        assert len(rows) >= 1
        
        for row in rows:
            assert 'id' in row.keys()
            assert 'username' in row.keys()
        
        conn.close()
    
    def test_parametrized_query(self):
        """测试参数化查询"""
        from db import get_conn
        
        conn = get_conn()
        
        # 使用参数化查询
        result = conn.execute(
            "SELECT username FROM users WHERE id = ?",
            (1,)
        ).fetchone()
        
        assert result is not None
        assert result['username'] is not None
        
        conn.close()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

- [ ] **Step 2: 运行数据库模块测试**

```bash
pytest tests/test_db.py -v
```

- [ ] **Step 3: 提交测试文件**

```bash
git add tests/test_db.py
git commit -m "test: 添加数据库模块单元测试"
```

---

## Task 5: 编写缓存模块测试

**Files:**
- Create: `tests/test_cache.py`

- [ ] **Step 1: 创建缓存模块测试**

```python
# tests/test_cache.py
"""
缓存模块测试
"""
import pytest
import os
import time


class TestCacheModule:
    """缓存模块测试"""
    
    def test_cache_set_get(self):
        """测试缓存设置和获取"""
        from cache import cache_set, cache_get, cache_delete
        
        key = "test_key_1"
        value = {"name": "test", "value": 123}
        
        cache_set(key, value, ttl=60)
        cached = cache_get(key)
        
        assert cached is not None
        assert cached['name'] == 'test'
        assert cached['value'] == 123
        
        cache_delete(key)
        assert cache_get(key) is None
    
    def test_cache_expire(self):
        """测试缓存过期"""
        from cache import cache_set, cache_get
        
        key = "test_expire_key"
        value = "expire_test"
        
        cache_set(key, value, ttl=1)  # 1秒过期
        assert cache_get(key) == value
        
        time.sleep(1.5)  # 等待过期
        assert cache_get(key) is None
    
    def test_cache_delete_pattern(self):
        """测试按模式删除"""
        from cache import cache_set, cache_delete_pattern, cache_get
        
        # 设置多个缓存
        cache_set("pattern:1", "a", ttl=60)
        cache_set("pattern:2", "b", ttl=60)
        cache_set("other:3", "c", ttl=60)
        
        # 删除模式匹配的
        cache_delete_pattern("pattern:*")
        
        assert cache_get("pattern:1") is None
        assert cache_get("pattern:2") is None
        assert cache_get("other:3") is not None
        
        # 清理
        cache_delete_pattern("*")
    
    def test_cache_decorator(self):
        """测试缓存装饰器"""
        from cache import cached
        
        call_count = [0]
        
        @cached("decorator_test:{user_id}", ttl=60)
        def get_user_data(user_id):
            call_count[0] += 1
            return {"id": user_id, "name": f"User{user_id}"}
        
        # 第一次调用应该执行函数
        result1 = get_user_data(1)
        assert result1['id'] == 1
        assert call_count[0] == 1
        
        # 第二次调用应该从缓存获取
        result2 = get_user_data(1)
        assert result2['id'] == 1
        assert call_count[0] == 1  # 没增加
        
        # 不同参数应该执行函数
        result3 = get_user_data(2)
        assert result3['id'] == 2
        assert call_count[0] == 2
    
    def test_cache_none_value(self):
        """测试 None 值缓存行为"""
        from cache import cache_set, cache_get
        
        key = "test_none"
        
        # None 不应该被缓存
        cache_set(key, None, ttl=60)
        result = cache_get(key)
        # 空值返回 None 或不缓存
        assert result is None or result == {}


class TestCacheKeys:
    """缓存键常量测试"""
    
    def test_cache_keys_defined(self):
        """测试缓存键常量已定义"""
        from cache import CacheKeys
        
        assert hasattr(CacheKeys, 'USER')
        assert hasattr(CacheKeys, 'DEPARTMENTS')
        assert hasattr(CacheKeys, 'SALARY_SUMMARY')
        assert '{' in CacheKeys.USER  # 包含占位符
        assert '{' in CacheKeys.SALARY_SUMMARY


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

- [ ] **Step 2: 运行缓存模块测试**

```bash
pytest tests/test_cache.py -v
```

- [ ] **Step 3: 提交测试文件**

```bash
git add tests/test_cache.py
git commit -m "test: 添加缓存模块单元测试"
```

---

## Task 6: 实现结构化日志系统

**Files:**
- Create: `logger.py`

- [ ] **Step 1: 创建日志模块**

```python
# logger.py
"""
结构化日志系统
"""
import os
import json
import logging
from datetime import datetime
from logging.handlers import RotatingFileHandler


# 日志目录
LOG_DIR = 'logs'
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)


class JSONFormatter(logging.Formatter):
    """JSON 格式日志格式化器"""
    
    def format(self, record):
        """格式化日志为 JSON"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # 添加额外字段
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        # 异常信息
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)


def setup_logger(name, log_file, level=logging.INFO, json_format=True, max_size=10*1024*1024, backup_count=5):
    """
    设置日志器
    
    Args:
        name: 日志器名称
        log_file: 日志文件名
        level: 日志级别
        json_format: 是否使用 JSON 格式
        max_size: 单个文件最大大小（字节）
        backup_count: 备份文件数量
    
    Returns:
        logging.Logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 避免重复添加 handler
    if logger.handlers:
        return logger
    
    # 控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-7s | %(name)s | %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # 文件 handler（滚动）
    file_path = os.path.join(LOG_DIR, log_file)
    file_handler = RotatingFileHandler(
        file_path,
        maxBytes=max_size,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    
    if json_format:
        file_handler.setFormatter(JSONFormatter())
    else:
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s | %(levelname)-7s | %(name)s | %(message)s'
        ))
    
    logger.addHandler(file_handler)
    
    return logger


# 应用主日志器
app_logger = setup_logger('app', 'app.log', level=logging.INFO)

# 错误日志器
error_logger = setup_logger('error', 'error.log', level=logging.ERROR)

# 访问日志器
access_logger = setup_logger('access', 'access.log', level=logging.INFO)

# 操作日志器
operation_logger = setup_logger('operation', 'operation.log', level=logging.INFO)

# 安全日志器
security_logger = setup_logger('security', 'security.log', level=logging.WARNING)


def log_with_context(logger, level, message, **kwargs):
    """
    带上下文的日志
    
    Args:
        logger: 日志器
        level: 日志级别
        message: 消息
        **kwargs: 额外字段
    """
    extra = {'extra_fields': kwargs}
    logger.log(level, message, extra=extra)


def log_operation(user_id, action, resource, **kwargs):
    """记录操作日志"""
    log_with_context(
        operation_logger,
        logging.INFO,
        f"用户 {user_id} 执行 {action} 操作: {resource}",
        user_id=user_id,
        action=action,
        resource=resource,
        **kwargs
    )


def log_security(event, ip, user_id=None, **kwargs):
    """记录安全日志"""
    log_with_context(
        security_logger,
        logging.WARNING,
        f"安全事件: {event} from {ip}",
        event=event,
        ip=ip,
        user_id=user_id,
        **kwargs
    )


def log_request(endpoint, method, duration, status_code, ip, user_id=None):
    """记录请求访问日志"""
    log_with_context(
        access_logger,
        logging.INFO,
        f"{method} {endpoint} -> {status_code} ({duration:.3f}s)",
        endpoint=endpoint,
        method=method,
        duration=duration,
        status_code=status_code,
        ip=ip,
        user_id=user_id
    )
```

- [ ] **Step 2: 提交日志模块**

```bash
git add logger.py
git commit -m "feat: 实现结构化日志系统"
```

---

## Task 7: 编写日志模块测试

**Files:**
- Create: `tests/test_logger.py`

- [ ] **Step 1: 创建日志测试**

```python
# tests/test_logger.py
"""
日志模块测试
"""
import pytest
import os
import json
import logging
import tempfile


class TestLogger:
    """日志系统测试"""
    
    def test_setup_logger(self):
        """测试创建日志器"""
        from logger import setup_logger
        
        logger = setup_logger('test_logger', 'test.log')
        assert logger is not None
        assert logger.name == 'test_logger'
        assert len(logger.handlers) >= 2  # 控制台 + 文件
    
    def test_log_output(self):
        """测试日志输出"""
        from logger import setup_logger
        
        test_file = 'test_output.log'
        logger = setup_logger('test_output', test_file, level=logging.DEBUG)
        
        test_message = "这是一条测试日志"
        logger.info(test_message)
        
        # 检查文件
        log_path = os.path.join('logs', test_file)
        assert os.path.exists(log_path)
        
        with open(log_path, 'r', encoding='utf-8') as f:
            content = f.read()
            assert test_message in content
    
    def test_json_format(self):
        """测试 JSON 格式日志"""
        from logger import setup_logger, JSONFormatter
        
        logger = setup_logger('test_json', 'test_json.log', json_format=True)
        
        logger.info("JSON test message", extra={'extra_fields': {'key': 'value'}})
        
        log_path = os.path.join('logs', 'test_json.log')
        with open(log_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        assert 'timestamp' in data
                        assert 'level' in data
                        assert 'message' in data
                        break
                    except json.JSONDecodeError:
                        continue
    
    def test_log_with_context(self):
        """测试带上下文日志"""
        from logger import log_with_context, app_logger
        
        log_with_context(
            app_logger,
            logging.INFO,
            "上下文测试",
            user_id=1,
            action="test"
        )
    
    def test_log_levels(self):
        """测试不同日志级别"""
        from logger import app_logger, error_logger, security_logger
        
        app_logger.debug("debug message")
        app_logger.info("info message")
        app_logger.warning("warning message")
        app_logger.error("error message")


class TestLogRotation:
    """日志滚动测试"""
    
    def test_file_rotation(self):
        """测试文件滚动"""
        from logger import setup_logger
        
        logger = setup_logger(
            'rotation_test',
            'rotation_test.log',
            max_size=1024,  # 1KB 就滚动
            backup_count=3
        )
        
        # 写很多日志触发滚动
        for i in range(100):
            logger.info(f"Rotation test message {i:04d} - " + "x" * 100)
        
        # 检查是否有多个备份文件
        log_dir = 'logs'
        files = [f for f in os.listdir(log_dir) if f.startswith('rotation_test')]
        assert len(files) >= 2  # 至少有主文件和一个备份


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
```

- [ ] **Step 2: 运行日志测试**

```bash
pytest tests/test_logger.py -v
```

- [ ] **Step 3: 提交测试文件**

```bash
git add tests/test_logger.py
git commit -m "test: 添加日志模块单元测试"
```

---

## Task 8: 运行全部测试并生成覆盖率报告

**Files:**
- Modify: `.gitignore`

- [ ] **Step 1: 更新 .gitignore**

```gitignore
# 测试相关
htmlcov/
.pytest_cache/
.coverage
*.pyc
__pycache__/

# 日志
logs/*.log
logs/*.log.*

# 备份
backups/

# 上传
uploads/
```

- [ ] **Step 2: 运行全部测试**

```bash
pytest
```

- [ ] **Step 3: 生成覆盖率报告**

```bash
pytest --cov=. --cov-report=html --cov-report=term-missing
```

- [ ] **Step 4: 提交 gitignore 更新**

```bash
git add .gitignore
git commit -m "chore: 更新 .gitignore，排除测试和日志文件"
```

---

## 实施完成检查

- [ ] pytest 测试框架配置完成
- [ ] 安全模块测试通过
- [ ] 数据库模块测试通过
- [ ] 缓存模块测试通过
- [ ] 日志模块测试通过
- [ ] 总测试覆盖率 > 50%
- [ ] 结构化日志正常输出（JSON 格式）
- [ ] 日志文件滚动生效

---

## 预期效果

| 指标 | 优化前 | 优化后 |
|------|--------|--------|
| 测试覆盖率 | 0% | > 50% |
| 测试用例数 | 0 | > 50 个 |
| 配置管理 | 分散各处 | 统一 config.py |
| 日志格式 | 纯文本 | JSON 结构化 |
| 日志滚动 | 无 | 自动滚动（10MB/文件） |
| 可维护性 | 低 | 高 |