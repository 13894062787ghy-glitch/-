# 性能优化子系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现数据库连接池、Redis 缓存、静态资源构建优化，提升系统性能 50%+

**Architecture:** 在现有 db.py 基础上添加 DBUtils 连接池，新增 cache.py 实现 Redis 缓存层，使用 Vite 构建 CSS/JS 静态资源

**Tech Stack:** DBUtils、redis-py、Vite、pymysql

---

## 文件结构

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 添加 DBUtils、redis 依赖 |
| `db.py` | 修改 | 添加连接池、慢查询监控 |
| `cache.py` | 创建 | Redis 缓存模块 |
| `config.py` | 创建 | 环境变量配置模块 |
| `package.json` | 创建 | Node.js 依赖配置 |
| `vite.config.js` | 创建 | Vite 构建配置 |
| `static/src/` | 创建 | 源代码目录 |
| `static/dist/` | 创建 | 构建输出目录 |
| `app.py` | 修改 | 集成缓存模块 |
| `.env.example` | 创建 | 环境变量模板 |

---

## Task 1: 安装依赖并配置环境变量

**Files:**
- Modify: `requirements.txt`
- Create: `.env.example`
- Create: `config.py`

- [ ] **Step 1: 修改 requirements.txt，添加依赖**

```txt
# requirements.txt 在末尾添加以下内容

# 性能优化依赖
DBUtils==3.1.0
redis==5.0.1
python-dotenv==1.0.1
```

- [ ] **Step 2: 安装新依赖**

```bash
pip install DBUtils redis python-dotenv
```

- [ ] **Step 3: 创建 .env.example 环境变量模板**

```env
# .env.example

# 数据库配置
DB_TYPE=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=admin123
DB_NAME=management

# Redis 配置
REDIS_URL=redis://localhost:6379/0
REDIS_ENABLED=true

# 性能配置
DB_POOL_SIZE=20
DB_POOL_MIN=5
SLOW_QUERY_THRESHOLD=0.5

# 应用配置
SECRET_KEY=your-secret-key-here
FLASK_DEBUG=false
```

- [ ] **Step 4: 创建 config.py 配置模块**

```python
# config.py
"""
配置管理模块 - 从环境变量读取配置
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """应用配置"""
    
    # 数据库配置
    DB_TYPE = os.environ.get('DB_TYPE', 'sqlite')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', '3306'))
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'management')
    
    # 连接池配置
    DB_POOL_SIZE = int(os.environ.get('DB_POOL_SIZE', '20'))
    DB_POOL_MIN = int(os.environ.get('DB_POOL_MIN', '5'))
    
    # Redis 配置
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    REDIS_ENABLED = os.environ.get('REDIS_ENABLED', 'true').lower() == 'true'
    
    # 性能配置
    SLOW_QUERY_THRESHOLD = float(os.environ.get('SLOW_QUERY_THRESHOLD', '0.5'))
    
    # 应用配置
    SECRET_KEY = os.environ.get('SECRET_KEY', os.urandom(32).hex())
    DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'


config = Config()
```

- [ ] **Step 5: 提交配置模块**

```bash
git add requirements.txt .env.example config.py
git commit -m "feat: 添加配置管理模块和性能优化依赖"
```

---

## Task 2: 实现 DBUtils 连接池

**Files:**
- Modify: `db.py`

- [ ] **Step 1: 在 db.py 开头添加导入**

```python
# db.py 在开头添加导入
import os
import time
import logging
from dbutils.pooled_db import PooledDB

from config import config
```

- [ ] **Step 2: 创建 MySQL 连接池（在 db.py 中）**

```python
# db.py 在导入后添加连接池初始化

# MySQL 连接池（全局）
_mysql_pool = None

def _init_mysql_pool():
    """初始化 MySQL 连接池"""
    global _mysql_pool
    if _mysql_pool is None:
        _mysql_pool = PooledDB(
            creator=pymysql,
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME,
            charset='utf8mb4',
            mincached=config.DB_POOL_MIN,
            maxcached=config.DB_POOL_SIZE,
            maxconnections=config.DB_POOL_SIZE * 2,
            blocking=True,
            ping=1,
        )
    return _mysql_pool
```

- [ ] **Step 3: 修改 get_conn 函数使用连接池**

```python
# db.py 替换原来的 get_conn 函数

def get_conn():
    """获取数据库连接（从连接池）"""
    if config.DB_TYPE == 'mysql':
        pool = _init_mysql_pool()
        conn = pool.connection()
        return MySQLConnectionWrapper(conn)
    else:
        # SQLite 保持原逻辑
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = DictRow
        return conn
```

- [ ] **Step 4: 提交连接池实现**

```bash
git add db.py
git commit -m "feat: 实现 DBUtils 连接池，连接复用"
```

---

## Task 3: 实现慢查询监控

**Files:**
- Modify: `db.py`

- [ ] **Step 1: 在 db.py 添加慢查询监控类**

```python
# db.py 在连接池代码后添加

# 慢查询日志
slow_query_logger = logging.getLogger('slow_query')
slow_query_logger.setLevel(logging.WARNING)
if not slow_query_logger.handlers:
    handler = logging.FileHandler('logs/slow_query.log')
    handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(message)s'
    ))
    slow_query_logger.addHandler(handler)


class SlowQueryMonitor:
    """慢查询监控器"""
    
    def __init__(self, threshold=config.SLOW_QUERY_THRESHOLD):
        self.threshold = threshold
    
    def log_query(self, sql, params, duration):
        """记录慢查询"""
        if duration > self.threshold:
            sql_short = sql[:200] if len(sql) > 200 else sql
            slow_query_logger.warning(
                f"慢查询 [{duration:.3f}s]: {sql_short} | 参数: {params}"
            )


slow_query_monitor = SlowQueryMonitor()
```

- [ ] **Step 2: 在 MySQLConnectionWrapper.execute 方法添加监控**

```python
# db.py 修改 MySQLConnectionWrapper 类的 execute 方法

def execute(self, sql, params=None):
    """执行 SQL 并监控"""
    start = time.time()
    
    # 转换 SQL 和参数
    sql = self._convert_sql(sql)
    if params:
        sql = self._convert_placeholders(sql)
        self._cursor.execute(sql, params)
    else:
        self._cursor.execute(sql)
    
    duration = time.time() - start
    slow_query_monitor.log_query(sql, params, duration)
    
    return self._cursor
```

- [ ] **Step 3: 创建 logs 目录**

```bash
mkdir logs
```

- [ ] **Step 4: 提交慢查询监控**

```bash
git add db.py logs/
git commit -m "feat: 添加慢查询监控，记录超过阈值的查询"
```

---

## Task 4: 实现 Redis 缓存模块

**Files:**
- Create: `cache.py`

- [ ] **Step 1: 创建 cache.py 缓存模块**

```python
# cache.py
"""
Redis 缓存模块
"""
import json
import redis
from functools import wraps
from config import config

# Redis 客户端（全局）
_redis_client = None


def get_redis():
    """获取 Redis 客户端"""
    global _redis_client
    if _redis_client is None and config.REDIS_ENABLED:
        try:
            _redis_client = redis.from_url(
                config.REDIS_URL,
                decode_responses=True
            )
            _redis_client.ping()
        except Exception as e:
            print(f"Redis 连接失败: {e}")
            _redis_client = None
    return _redis_client


def cache_get(key):
    """获取缓存"""
    client = get_redis()
    if client:
        data = client.get(key)
        if data:
            return json.loads(data)
    return None


def cache_set(key, value, ttl=300):
    """设置缓存"""
    client = get_redis()
    if client:
        client.setex(key, ttl, json.dumps(value))


def cache_delete(key):
    """删除缓存"""
    client = get_redis()
    if client:
        client.delete(key)


def cache_delete_pattern(pattern):
    """删除匹配模式的缓存"""
    client = get_redis()
    if client:
        keys = client.keys(pattern)
        if keys:
            client.delete(*keys)


def cached(key_template, ttl=300):
    """
    缓存装饰器
    
    用法:
        @cached('user:{user_id}', ttl=600)
        def get_user(user_id):
            return query_user(user_id)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 构建缓存键
            key = key_template.format(*args, **kwargs)
            
            # 尝试从缓存获取
            cached_data = cache_get(key)
            if cached_data is not None:
                return cached_data
            
            # 执行函数
            result = func(*args, **kwargs)
            
            # 存入缓存
            if result is not None:
                cache_set(key, result, ttl)
            
            return result
        return wrapper
    return decorator


class CacheKeys:
    """缓存键常量"""
    
    USER = 'user:{user_id}'
    USER_MENU = 'user_menu:{user_id}'
    DEPARTMENTS = 'departments'
    DEPARTMENT = 'department:{dept_id}'
    SALARY_SUMMARY = 'salary_summary:{year}:{month}'
    STATS_DAILY = 'stats:daily:{date}'
    STATS_MONTHLY = 'stats:monthly:{year}:{month}'
```

- [ ] **Step 2: 提交缓存模块**

```bash
git add cache.py
git commit -m "feat: 实现 Redis 缓存模块"
```

---

## Task 5: 在 app.py 中集成缓存

**Files:**
- Modify: `app.py`

- [ ] **Step 1: 在 app.py 开头添加导入**

```python
# app.py 在开头添加
from cache import cache_get, cache_set, cache_delete, cached, CacheKeys
```

- [ ] **Step 2: 缓存部门列表查询**

找到获取部门列表的代码（约在 app.py 中），替换为：

```python
# app.py 修改部门列表查询

@app.route('/departments')
def department_list():
    # 尝试从缓存获取
    departments = cache_get(CacheKeys.DEPARTMENTS)
    
    if departments is None:
        conn = get_conn()
        departments = conn.execute(
            'SELECT * FROM departments ORDER BY name'
        ).fetchall()
        departments = [dict(r) for r in departments]
        conn.close()
        
        # 存入缓存（1小时）
        cache_set(CacheKeys.DEPARTMENTS, departments, 3600)
    
    return render_template('department/list.html', departments=departments)
```

- [ ] **Step 3: 缓存用户信息查询**

```python
# app.py 修改登录后的用户信息获取

@cached(CacheKeys.USER, ttl=1800)
def get_user_info(user_id):
    """获取用户信息（带缓存）"""
    conn = get_conn()
    user = conn.execute(
        'SELECT * FROM users WHERE id = ?', (user_id,)
    ).fetchone()
    conn.close()
    return dict(user) if user else None
```

- [ ] **Step 4: 提交缓存集成**

```bash
git add app.py
git commit -m "feat: 集成缓存，缓存部门列表和用户信息"
```

---

## Task 6: 创建 Vite 构建配置

**Files:**
- Create: `package.json`
- Create: `vite.config.js`
- Create: `static/src/main.js`
- Create: `static/src/main.css`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "salary-management",
  "version": "1.0.0",
  "scripts": {
    "build": "vite build",
    "dev": "vite",
    "preview": "vite preview"
  },
  "devDependencies": {
    "vite": "^5.0.0"
  }
}
```

- [ ] **Step 2: 安装 Node.js 依赖**

```bash
npm install
```

- [ ] **Step 3: 创建 vite.config.js**

```javascript
// vite.config.js
import { defineConfig } from 'vite';
import path from 'path';

export default defineConfig({
  root: 'static/src',
  publicDir: false,
  build: {
    outDir: path.resolve(__dirname, 'static/dist'),
    emptyOutDir: true,
    rollupOptions: {
      input: {
        main: path.resolve(__dirname, 'static/src/main.js'),
        enhance: path.resolve(__dirname, 'static/src/enhance.css')
      },
      output: {
        entryFileNames: '[name].[hash].js',
        chunkFileNames: '[name].[hash].js',
        assetFileNames: '[name].[hash].[ext]'
      }
    },
    minify: 'terser',
    sourcemap: false
  }
});
```

- [ ] **Step 4: 创建 static/src 目录并迁移文件**

```bash
mkdir static/src
cp static/enhance.js static/src/main.js
cp static/enhance.css static/src/enhance.css
cp static/mobile.css static/src/mobile.css
```

- [ ] **Step 5: 创建 static/src/main.js 入口文件**

```javascript
// static/src/main.js
// 导入 CSS
import './enhance.css';
import './mobile.css';

// 原 enhance.js 内容迁移到这里
// ...（保持原有功能代码）
```

- [ ] **Step 6: 执行构建**

```bash
npm run build
```

- [ ] **Step 7: 提交构建配置**

```bash
git add package.json vite.config.js static/src/
git commit -m "feat: 创建 Vite 构建配置"
```

---

## Task 7: 修改模板使用构建后的静态资源

**Files:**
- Modify: `templates/layout.html`

- [ ] **Step 1: 在 layout.html 添加构建资源引用**

找到 CSS/JS 引用部分，替换为动态加载构建后的资源：

```html
<!-- templates/layout.html 在 head 部分 -->

{% if config.DEBUG %}
<!-- 开发模式：使用原始文件 -->
<link rel="stylesheet" href="{{ url_for('static', filename='enhance.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='mobile.css') }}">
<script src="{{ url_for('static', filename='enhance.js') }}"></script>
{% else %}
<!-- 生产模式：使用构建后的文件 -->
<link rel="stylesheet" href="{{ url_for('static', filename='dist/main.css') }}">
<script src="{{ url_for('static', filename='dist/main.js') }}" defer></script>
{% endif %}
```

- [ ] **Step 2: 提交模板修改**

```bash
git add templates/layout.html
git commit -m "feat: 模板支持构建后的静态资源"
```

---

## Task 8: 添加数据库索引优化

**Files:**
- Create: `scripts/add_indexes.sql`

- [ ] **Step 1: 创建索引优化脚本**

```sql
-- scripts/add_indexes.sql

-- 工资表索引
CREATE INDEX IF NOT EXISTS idx_salary_year_month 
ON salary_info(salary_year, salary_month);

CREATE INDEX IF NOT EXISTS idx_salary_dept 
ON salary_info(department_name);

CREATE INDEX IF NOT EXISTS idx_salary_emp 
ON salary_info(personal_salary_no);

-- 考勤表索引
CREATE INDEX IF NOT EXISTS idx_attendance_date 
ON attendance(attendance_date);

CREATE INDEX IF NOT EXISTS idx_attendance_emp 
ON attendance(employee_id);

-- 请假表索引
CREATE INDEX IF NOT EXISTS idx_leave_status 
ON leave_requests(status);

CREATE INDEX IF NOT EXISTS idx_leave_emp 
ON leave_requests(employee_id);

-- 报销表索引
CREATE INDEX IF NOT EXISTS idx_reimb_status 
ON reimbursements(status);

CREATE INDEX IF NOT EXISTS idx_reimb_emp 
ON reimbursements(employee_id);

-- 登录日志索引
CREATE INDEX IF NOT EXISTS idx_login_time 
ON login_logs(created_at);

CREATE INDEX IF NOT EXISTS idx_login_user 
ON login_logs(user_id);

-- 用户表索引
CREATE INDEX IF NOT EXISTS idx_user_type 
ON users(user_type);

CREATE INDEX IF NOT EXISTS idx_user_username 
ON users(username);
```

- [ ] **Step 2: 执行索引创建**

```bash
mysql -u root -padmin123 management < scripts/add_indexes.sql
```

- [ ] **Step 3: 提交索引脚本**

```bash
git add scripts/add_indexes.sql
git commit -m "feat: 添加数据库索引优化脚本"
```

---

## Task 9: 测试验证性能优化

**Files:**
- Create: `tests/test_performance.py`

- [ ] **Step 1: 创建性能测试脚本**

```python
# tests/test_performance.py
"""
性能优化测试
"""
import os
import sys
import time

os.environ['DB_TYPE'] = 'mysql'
os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_USER'] = 'root'
os.environ['DB_PASSWORD'] = 'admin123'
os.environ['DB_NAME'] = 'management'
os.environ['REDIS_URL'] = 'redis://localhost:6379/0'

from db import get_conn
from cache import cache_get, cache_set, CacheKeys


def test_connection_pool():
    """测试连接池"""
    print("测试连接池...")
    
    # 连续获取10次连接
    start = time.time()
    connections = []
    for i in range(10):
        conn = get_conn()
        connections.append(conn)
    
    acquire_time = time.time() - start
    
    # 释放连接
    for conn in connections:
        conn.close()
    
    print(f"  获取10个连接耗时: {acquire_time:.3f}s")
    print(f"  平均每次: {acquire_time/10:.3f}s")
    assert acquire_time < 0.5, "连接池获取太慢"


def test_cache():
    """测试缓存"""
    print("测试 Redis 缓存...")
    
    # 设置缓存
    test_data = {'id': 1, 'name': 'test'}
    cache_set('test_key', test_data, ttl=60)
    
    # 获取缓存
    cached = cache_get('test_key')
    
    print(f"  设置缓存成功")
    print(f"  获取缓存: {cached}")
    assert cached == test_data, "缓存数据不一致"
    
    # 删除缓存
    from cache import cache_delete
    cache_delete('test_key')
    assert cache_get('test_key') is None, "缓存未删除"


def test_query_speed():
    """测试查询速度"""
    print("测试查询速度...")
    
    conn = get_conn()
    
    # 测试简单查询
    start = time.time()
    for i in range(100):
        conn.execute('SELECT 1').fetchone()
    simple_time = time.time() - start
    
    # 测试复杂查询
    start = time.time()
    conn.execute('SELECT COUNT(*) FROM salary_info').fetchone()
    count_time = time.time() - start
    
    conn.close()
    
    print(f"  100次简单查询: {simple_time:.3f}s")
    print(f"  COUNT查询: {count_time:.3f}s")
    assert simple_time < 1.0, "简单查询太慢"
    assert count_time < 0.5, "COUNT查询太慢"


if __name__ == '__main__':
    test_connection_pool()
    test_cache()
    test_query_speed()
    print("\n✓ 性能优化测试通过")
```

- [ ] **Step 2: 运行性能测试**

```bash
python tests/test_performance.py
```

- [ ] **Step 3: 提交测试脚本**

```bash
git add tests/test_performance.py
git commit -m "test: 添加性能优化测试"
```

---

## 实施完成检查

- [ ] 连接池工作正常（连接复用）
- [ ] Redis 缓存生效（热点数据缓存）
- [ ] 慢查询日志记录（threshold 500ms）
- [ ] 索引创建成功（查询速度提升）
- [ ] Vite 构建成功（静态资源压缩）
- [ ] 性能测试通过

---

## 预期效果

| 指标 | 优化前 | 优化后 | 提升 |
|------|--------|--------|------|
| 数据库连接获取 | 50-100ms | 5-10ms | 80%+ |
| 热点数据查询 | 50-100ms | 5-10ms | 90%+ |
| 静态资源加载 | 多请求 | 合并压缩 | 50%+ |
| 慢查询识别 | 无 | 自动记录 | 新增 |