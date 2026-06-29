# 工资管理系统全面优化设计文档

## 项目概述

**项目名称**: 工资管理系统全面优化  
**版本**: 1.0  
**日期**: 2026-06-29  
**状态**: 待审批

---

## 一、性能优化设计

### 1.1 数据库连接池

**目标**: 减少数据库连接创建/关闭开销，提升系统吞吐量

**方案**: 使用 DBUtils 连接池

**技术选型**:
- 库: `DBUtils` (PyMySQL 兑换版)
- 连接池大小: 最小 5，最大 20
- 连接回收: 300 秒空闲后回收

**实现细节**:

```python
# db.py 改造
from dbutils.pooled_db import PooledDB
import pymysql

# MySQL 连接池配置
MYSQL_POOL = PooledDB(
    creator=pymysql,
    host='127.0.0.1',
    user='root',
    password='admin123',
    database='management',
    charset='utf8mb4',
    mincached=5,
    maxcached=20,
    maxconnections=50,
    blocking=True,
    ping=1,  # 检查连接是否存活
)

def get_conn():
    return MYSQL_POOL.connection()
```

**改动范围**:
- 修改 `db.py`: 替换直接连接为连接池
- 安装依赖: `pip install DBUtils`

**预期效果**:
- 连接复用率提升 80%+
- 数据库连接开销降低 70%

---

### 1.2 Redis 缓存系统

**目标**: 缓存热点数据，减少数据库查询，加速页面响应

**方案**: Redis 作为缓存层

**技术选型**:
- 库: `redis-py`
- 缓存策略: TTL 过期 + LRU 淘汰
- 数据结构: String（简单值）、Hash（对象）、List（列表）

**缓存策略**:

| 数据类型 | 缓存键格式 | TTL | 示例 |
|----------|------------|-----|------|
| 用户信息 | `user:{id}` | 30分钟 | `user:1` |
| 部门列表 | `departments` | 1小时 | `departments` |
| 菜单权限 | `user_menu:{user_id}` | 30分钟 | `user_menu:1` |
| 统计数据 | `stats:{type}:{date}` | 5分钟 | `stats:daily:2026-06-29` |
| 工资汇总 | `salary_summary:{year}:{month}` | 10分钟 | `salary_summary:2024:1` |

**实现细节**:

```python
# cache.py 新增文件
import redis
import json
import os

REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
redis_client = redis.from_url(REDIS_URL)

def cache_get(key):
    """获取缓存"""
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None

def cache_set(key, value, ttl=300):
    """设置缓存"""
    redis_client.setex(key, ttl, json.dumps(value))

def cache_delete(key):
    """删除缓存"""
    redis_client.delete(key)

def cache_decorator(key_template, ttl=300):
    """缓存装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            key = key_template.format(*args, **kwargs)
            cached = cache_get(key)
            if cached:
                return cached
            result = func(*args, **kwargs)
            cache_set(key, result, ttl)
            return result
        return wrapper
    return decorator
```

**改动范围**:
- 新增 `cache.py`: Redis 缓存模块
- 修改 `app.py`: 在查询热点数据时使用缓存
- 安装依赖: `pip install redis`
- 环境变量: `REDIS_URL=redis://localhost:6379/0`

**预期效果**:
- 热点数据响应时间从 50-100ms 降至 5-10ms
- 数据库查询压力降低 50%

---

### 1.3 静态资源构建优化

**目标**: 减少 HTTP 请求数，压缩静态资源大小

**方案**: Webpack 构建

**技术选型**:
- 构建工具: Webpack 5
- CSS 处理: css-loader + mini-css-extract-plugin
- JS 处理: babel-loader + terser-webpack-plugin
- 输出目录: `static/dist/`

**构建配置**:

```javascript
// webpack.config.js
const path = require('path');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');
const TerserPlugin = require('terser-webpack-plugin');

module.exports = {
    entry: {
        main: ['./static/enhance.js'],
        styles: ['./static/enhance.css', './static/mobile.css']
    },
    output: {
        path: path.resolve(__dirname, 'static/dist'),
        filename: '[name].[contenthash].js',
        clean: true
    },
    module: {
        rules: [
            {
                test: /\.css$/,
                use: [MiniCssExtractPlugin.loader, 'css-loader']
            },
            {
                test: /\.js$/,
                use: 'babel-loader'
            }
        ]
    },
    plugins: [
        new MiniCssExtractPlugin({
            filename: '[name].[contenthash].css'
        })
    ],
    optimization: {
        minimize: true,
        minimizer: [new TerserPlugin()]
    }
};
```

**改动范围**:
- 新增 `webpack.config.js`
- 新增 `package.json`（Node.js 依赖）
- 修改模板: 引用构建后的压缩文件
- 添加构建命令: `npm run build`

**预期效果**:
- JS 文件大小减少 40-60%
- CSS 文件大小减少 30-50%
- HTTP 请求数减少 50%

---

### 1.4 数据库查询优化

**目标**: 识别慢查询，添加缺失索引，提升查询效率

**方案**: 慢查询监控 + 索引优化

**实现细节**:

```python
# db.py 添加慢查询监控
import time
import logging

SLOW_QUERY_THRESHOLD = 0.5  # 500ms

class SlowQueryMonitor:
    def __init__(self, threshold=SLOW_QUERY_THRESHOLD):
        self.threshold = threshold
        self.logger = logging.getLogger('slow_query')
    
    def log_query(self, sql, params, duration):
        if duration > self.threshold:
            self.logger.warning(
                f"慢查询 [{duration:.3f}s]: {sql[:200]} | 参数: {params}"
            )

# 在 execute 方法中添加监控
def execute(self, sql, params=None):
    start = time.time()
    # ... 执行查询 ...
    duration = time.time() - start
    self.slow_query_monitor.log_query(sql, params, duration)
    return result
```

**索引优化建议**:

| 表 | 建议索引 | 原因 |
|----|----------|------|
| `salary_info` | `idx_salary_year_month` (salary_year, salary_month) | 按月查询工资 |
| `attendance` | `idx_attendance_date` (attendance_date) | 按日期查询考勤 |
| `leave_requests` | `idx_leave_status` (status) | 查询待审批请假 |
| `reimbursements` | `idx_reimb_status` (status) | 查询待审批报销 |
| `login_logs` | `idx_login_time` (created_at) | 登录日志查询 |

**改动范围**:
- 修改 `db.py`: 添加慢查询监控
- 修改 `models.py`: 添加缺失索引
- 配置日志: 输出到 `logs/slow_query.log`

**预期效果**:
- 常见查询响应时间降至 50ms 以下
- 识别并解决性能瓶颈

---

## 二、安全加固设计

### 2.1 密码哈希升级 (Argon2)

**目标**: 使用更安全的密码哈希算法，抵抗 GPU/ASIC 破解

**方案**: Argon2id 哈希算法

**技术选型**:
- 库: `argon2-cffi`
- 算法: Argon2id（混合模式）
- 参数: time_cost=3, memory_cost=64MB, parallelism=4

**实现细节**:

```python
# security.py 改造
from argon2 import PasswordHasher, exceptions

ph = PasswordHasher(
    time_cost=3,
    memory_cost=65536,  # 64MB
    parallelism=4,
    hash_len=32,
    salt_len=16
)

def hash_password(password):
    """生成 Argon2 哈希密码"""
    return ph.hash(password)

def verify_password(hashed_password, password):
    """验证密码"""
    try:
        ph.verify(hashed_password, password)
        return True
    except exceptions.VerifyMismatchError:
        return False
    except exceptions.VerificationError:
        return False

def needs_rehash(hashed_password):
    """检查是否需要重新哈希"""
    return ph.check_needs_rehash(hashed_password)
```

**迁移策略**:
- 新用户直接使用 Argon2
- 旧用户登录时自动升级（检测哈希格式）
- 保持向后兼容（同时支持 pbkdf2 和 Argon2）

**改动范围**:
- 修改 `security.py`: 替换哈希函数
- 修改用户注册/登录逻辑
- 安装依赖: `pip install argon2-cffi`

**预期效果**:
- 密码安全性提升 10 倍以上
- 抗 GPU/ASIC 破解能力增强

---

### 2.2 文件上传安全加固

**目标**: 验证上传文件类型，防止恶意文件上传

**方案**: 扩展名白名单 + MIME 类型验证

**实现细节**:

```python
# utils.py 改造
import magic  # python-magic 库

ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
    'document': ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx'],
    'data': ['csv', 'json', 'xml'],
    'archive': ['zip', 'rar']
}

ALLOWED_MIME_TYPES = {
    'image/jpeg', 'image/png', 'image/gif', 'image/webp',
    'application/pdf',
    'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/csv', 'application/json', 'application/xml',
    'application/zip', 'application/x-rar-compressed'
}

def validate_file_type(file_path, allowed_categories=None):
    """验证文件类型"""
    # 1. 检查扩展名
    ext = os.path.splitext(file_path)[1].lower().lstrip('.')
    
    if allowed_categories:
        allowed_exts = []
        for cat in allowed_categories:
            allowed_exts.extend(ALLOWED_EXTENSIONS.get(cat, []))
    else:
        allowed_exts = sum(ALLOWED_EXTENSIONS.values(), [])
    
    if ext not in allowed_exts:
        raise ValueError(f"不允许的文件扩展名: {ext}")
    
    # 2. 检查 MIME 类型（读取文件内容）
    mime_type = magic.from_file(file_path, mime=True)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValueError(f"不允许的文件类型: {mime_type}")
    
    return True
```

**改动范围**:
- 修改 `utils.py`: 添加文件验证函数
- 修改上传处理逻辑: 调用验证函数
- 安装依赖: `pip install python-magic-bin` (Windows)

**预期效果**:
- 阻止伪装扩展名的恶意文件
- 防止上传可执行文件（exe, bat, sh 等）

---

### 2.3 API 频率限制

**目标**: 防止暴力破解和 API 滥用

**方案**: 分级限制 + IP 黑名单

**技术选型**:
- 库: `Flask-Limiter`
- 存储: Redis（共享限制状态）

**限制规则**:

| API 类型 | 限制规则 | 说明 |
|----------|----------|------|
| 登录接口 | 5次/分钟 | 防暴力破解 |
| 密码重置 | 3次/小时 | 滥用 |
| 搜索接口 | 30次/分钟 | 防爬取 |
| 导出接口 | 5次/分钟 | 防批量导出 |
| 默认 API | 100次/分钟 | 通用限制 |

**实现细节**:

```python
# app.py 添加限制
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    storage_uri="redis://localhost:6379/1",
    default_limits=["100 per minute"]
)

# 登录接口限制
@app.route('/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    # ...

# IP 黑名单
BLACKLIST_KEY = "ip_blacklist"

def is_blacklisted(ip):
    return redis_client.sismember(BLACKLIST_KEY, ip)

def add_to_blacklist(ip, reason, duration=3600):
    redis_client.sadd(BLACKLIST_KEY, ip)
    redis_client.setex(f"blacklist_reason:{ip}", duration, reason)

def check_blacklist():
    ip = get_remote_address()
    if is_blacklisted(ip):
        abort(403, "IP 已被封禁")
```

**改动范围**:
- 修改 `app.py`: 添加 Flask-Limiter 配置
- 新增 IP 黑名单管理模块
- 安装依赖: `pip install Flask-Limiter`

**预期效果**:
- 登录暴力破解成功率降至接近 0
- API 滥用请求减少 95%

---

### 2.4 日志审计增强

**目标**: 记录关键操作和安全事件，便于审计和问题排查

**方案**: 操作日志 + 安全日志分离

**日志类型**:

| 类型 | 记录内容 | 存储位置 |
|------|----------|----------|
| 操作日志 | 增删改操作 | `logs/operation.log` |
| 安全日志 | 登录失败、异常请求、黑名单 | `logs/security.log` |
| 慢查询日志 | 执行时间 >500ms 的查询 | `logs/slow_query.log` |

**实现细节**:

```python
# audit.py 新增文件
import logging
import json
from datetime import datetime

# 操作日志
operation_logger = logging.getLogger('operation')
operation_logger.addHandler(logging.FileHandler('logs/operation.log'))

# 安全日志
security_logger = logging.getLogger('security')
security_logger.addHandler(logging.FileHandler('logs/security.log'))

def log_operation(user_id, action, resource_type, resource_id, details=None):
    """记录操作日志"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'user_id': user_id,
        'action': action,  # create, update, delete
        'resource_type': resource_type,
        'resource_id': resource_id,
        'details': details
    }
    operation_logger.info(json.dumps(log_entry))

def log_security(event_type, ip, user_id=None, details=None):
    """记录安全事件"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'event_type': event_type,  # login_failed, brute_force, blacklist_add
        'ip': ip,
        'user_id': user_id,
        'details': details
    }
    security_logger.warning(json.dumps(log_entry))
```

**改动范围**:
- 新增 `audit.py`: 日志审计模块
- 修改关键操作处调用日志函数
- 创建 `logs/` 目录

**预期效果**:
- 完整的操作历史记录
- 快速定位安全事件

---

## 三、用户体验优化设计

### 3.1 ECharts 数据仪表盘

**目标**: 直观展示统计数据，支持多图表联动

**方案**: ECharts 完整仪表盘

**图表类型**:

| 图表 | 用途 | 数据来源 |
|------|------|----------|
| 折线图 | 工资趋势 | salary_info 月汇总 |
| 饼图 | 部门工资分布 | salary_info 部门汇总 |
| 柱状图 | 考勤统计 | attendance 状态分布 |
| 漏斗图 | 招聘流程 | resumes 各阶段数量 |
| 地图 | 员工分布 | employees 地域统计 |

**实现细节**:

```javascript
// dashboard_charts.js
const charts = {
    salaryTrend: null,
    deptDistribution: null,
    attendanceStats: null
};

function initCharts() {
    // 工资趋势折线图
    charts.salaryTrend = echarts.init(document.getElementById('salary-trend'));
    charts.salaryTrend.setOption({
        title: { text: '工资趋势' },
        xAxis: { type: 'category' },
        yAxis: { type: 'value' },
        series: [{ type: 'line', smooth: true }]
    });
    
    // 部门分布饼图
    charts.deptDistribution = echarts.init(document.getElementById('dept-pie'));
    // ...
    
    // 考勤统计柱状图
    charts.attendanceStats = echarts.init(document.getElementById('attendance-bar'));
    // ...
}

function refreshCharts() {
    fetch('/api/dashboard/stats')
        .then(res => res.json())
        .then(data => {
            charts.salaryTrend.setOption({
                xAxis: { data: data.months },
                series: [{ data: data.salaries }]
            });
        });
}
```

**改动范围**:
- 新增 `static/dist/dashboard_charts.js`
- 修改 `dashboard.html`: 添加图表容器
- 新增 API: `/api/dashboard/stats`

**预期效果**:
- 数据可视化程度提升
- 支持实时数据刷新

---

### 3.2 Excel 导出功能

**目标**: 支持导出 Excel 格式，方便办公使用

**方案**: openpyxl 生成 Excel

**实现细节**:

```python
# export.py 新增
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border

def export_to_excel(data, filename, headers=None):
    """导出数据到 Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = filename
    
    # 表头样式
    header_font = Font(bold=True)
    header_align = Alignment(horizontal='center')
    
    # 写入表头
    if headers:
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.alignment = header_align
    
    # 写入数据
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, value in enumerate(row_data, 1):
            ws.cell(row=row_idx, column=col_idx, value=value)
    
    return wb

@app.route('/salary/export_excel')
def export_salary_excel():
    data = get_salary_data()
    headers = ['工号', '姓名', '基本工资', '实发工资', ...]
    wb = export_to_excel(data, '工资信息', headers)
    
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='工资信息.xlsx'
    )
```

**改动范围**:
- 新增 `export.py`: Excel 导出模块
- 修改导出路由: 支持 Excel 格式
- 安装依赖: `pip install openpyxl`

**预期效果**:
- 支持 Excel 导出
- 格式美观，可直接打印

---

### 3.3 消息通知系统

**目标**: 实时推送系统消息，邮件提醒重要事件

**方案**: WebSocket + SMTP 邮件

**实现细节**:

```python
# notification.py 新增
from flask_socketio import SocketIO, emit
import smtplib
from email.mime.text import MIMEText

socketio = SocketIO(app)

# WebSocket 实时通知
def send_notification(user_id, message, type='info'):
    """发送实时通知"""
    emit('notification', {
        'message': message,
        'type': type,
        'timestamp': datetime.now().isoformat()
    }, room=f'user_{user_id}')

# 邮件通知
def send_email(to, subject, body):
    """发送邮件"""
    msg = MIMEText(body, 'html')
    msg['Subject'] = subject
    msg['To'] = to
    
    smtp = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    smtp.sendmail(SMTP_FROM, to, msg.as_string())
    smtp.quit()

# 通知事件
@app.route('/api/notifications')
def get_notifications():
    """获取用户通知列表"""
    # ...
```

**改动范围**:
- 新增 `notification.py`: 通知模块
- 修改 `app.py`: 集成 SocketIO
- 安装依赖: `pip install flask-socketio`

**预期效果**:
- 实时推送审批通知
- 邮件提醒重要事项

---

## 四、功能增强设计

### 4.1 自动备份与恢复

**目标**: 定期备份数据库，支持一键恢复

**方案**: 定时备份 + 手动恢复

**实现细节**:

```python
# backup.py 增强
import os
from datetime import datetime

BACKUP_DIR = 'backups'
BACKUP_RETENTION = 30  # 保留30天

def auto_backup():
    """自动备份"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = f"{BACKUP_DIR}/backup_{timestamp}.sql"
    
    # mysqldump 备份
    cmd = f"mysqldump -u root -p{PASSWORD} management > {backup_file}"
    os.system(cmd)
    
    # 清理旧备份
    cleanup_old_backups()
    
    return backup_file

def restore_backup(backup_file):
    """恢复备份"""
    cmd = f"mysql -u root -p{PASSWORD} management < {backup_file}"
    os.system(cmd)

def cleanup_old_backups():
    """清理过期备份"""
    now = datetime.now()
    for f in os.listdir(BACKUP_DIR):
        file_time = datetime.strptime(f.split('_')[1], '%Y%m%d')
        if (now - file_time).days > BACKUP_RETENTION:
            os.remove(os.path.join(BACKUP_DIR, f))
```

**改动范围**:
- 修改 `backup.py`: 自动备份逻辑
- 添加定时任务（APScheduler）
- 新增恢复界面

**预期效果**:
- 每日自动备份
- 数据丢失可恢复

---

### 4.2 定时任务系统

**目标**: 自动执行周期性任务

**方案**: APScheduler 定时任务

**任务列表**:

| 任务 | 执行时间 | 功能 |
|------|----------|------|
| 自动备份 | 每天 02:00 | 备份数据库 |
| 考勤统计 | 每天 08:00 | 计算昨日考勤 |
| 工资计算 | 每月 25日 | 计算当月工资 |
| 生日提醒 | 每天 09:00 | 发送生日祝福邮件 |

**实现细节**:

```python
# scheduler.py 新增
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

# 每日备份
scheduler.add_job(
    auto_backup,
    'cron',
    hour=2,
    minute=0
)

# 考勤统计
scheduler.add_job(
    calculate_attendance,
    'cron',
    hour=8,
    minute=0
)

# 工资计算
scheduler.add_job(
    calculate_salary,
    'cron',
    day=25,
    hour=0,
    minute=0
)

scheduler.start()
```

**改动范围**:
- 新增 `scheduler.py`: 定时任务模块
- 修改 `app.py`: 启动调度器
- 安装依赖: `pip install APScheduler`

**预期效果**:
- 自动执行周期任务
- 减少人工干预

---

### 4.3 数据导入校验增强

**目标**: 导入前校验数据格式，提供详细错误提示

**方案**: 预检机制 + 错误报告

**实现细节**:

```python
# import.py 增强
def validate_import_data(file_path, template_type):
    """校验导入数据"""
    errors = []
    
    # 读取文件
    data = read_csv(file_path)
    
    # 字段校验
    required_fields = get_required_fields(template_type)
    for row_idx, row in enumerate(data):
        for field in required_fields:
            if not row.get(field):
                errors.append({
                    'row': row_idx + 1,
                    'field': field,
                    'error': '必填字段缺失'
                })
        
        # 格式校验
        if row.get('salary_year') and not is_valid_year(row['salary_year']):
            errors.append({
                'row': row_idx + 1,
                'field': 'salary_year',
                'error': '年份格式错误'
            })
    
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'total_rows': len(data)
    }
```

**改动范围**:
- 修改 `import.py`: 校验逻辑
- 新增导入预检页面

**预期效果**:
- 导入失败率降低
- 错误信息清晰

---

## 五、架构改进设计

### 5.1 单元测试

**目标**: 核心功能有测试覆盖

**方案**: pytest 测试框架

**测试覆盖**:

| 模块 | 测试项 |
|------|--------|
| `security.py` | 密码哈希、验证 |
| `db.py` | 连接、查询、转换 |
| `app.py` | 路由、权限 |

**实现细节**:

```python
# tests/test_security.py
import pytest
from security import hash_password, verify_password

def test_argon2_hash():
    password = "test123"
    hashed = hash_password(password)
    assert hashed.startswith('$argon2')
    assert verify_password(hashed, password)

def test_password_verify_fail():
    hashed = hash_password("correct")
    assert not verify_password(hashed, "wrong")
```

**改动范围**:
- 新增 `tests/` 目录
- 配置 pytest
- 添加覆盖率报告

**预期效果**:
- 测试覆盖率 >70%
- 快速发现问题

---

### 5.2 配置管理

**目标**: 环境变量统一管理

**方案**: .env 配置文件

**实现细节**:

```python
# config.py 新增
from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    DB_TYPE = os.environ.get('DB_TYPE', 'sqlite')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'management')
    
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-key')
    
    SMTP_SERVER = os.environ.get('SMTP_SERVER')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
```

```env
# .env 示例
DB_TYPE=mysql
DB_HOST=127.0.0.1
DB_USER=root
DB_PASSWORD=admin123
DB_NAME=management
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here
```

**改动范围**:
- 新增 `config.py`: 配置模块
- 新增 `.env.example`: 配置模板
- 安装依赖: `pip install python-dotenv`

**预期效果**:
- 配置集中管理
- 不同环境配置切换

---

## 实施计划

### 阶段一：性能 + 安全（预计 1-2 周）

| 任务 | 预计时间 | 优先级 |
|------|----------|--------|
| DBUtils 连接池 | 1天 | P0 |
| Redis 缓存 | 2天 | P0 |
| Argon2 密码 | 1天 | P0 |
| 文件上传安全 | 1天 | P1 |
| API 频率限制 | 1天 | P1 |
| 日志审计 | 1天 | P1 |
| 慢查询监控 | 1天 | P1 |
| 索引优化 | 1天 | P1 |

### 阶段二：用户体验 + 功能（预计 1-2 周）

| 任务 | 预计时间 | 优先级 |
|------|----------|--------|
| ECharts 仪表盘 | 3天 | P2 |
| Excel 导出 | 1天 | P2 |
| 消息通知 | 2天 | P2 |
| 自动备份 | 1天 | P2 |
| 定时任务 | 2天 | P2 |
| 数据校验 | 1天 | P2 |

### 阶段三：架构改进（持续优化）

| 任务 | 预计时间 | 优先级 |
|------|----------|--------|
| Webpack 构建 | 3天 | P3 |
| 单元测试 | 3天 | P3 |
| 配置管理 | 1天 | P3 |

---

## 风险评估

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| Redis 服务不稳定 | 缓存失效 | 降级到内存缓存 |
| Argon2 性能开销 | 登录变慢 | 参数调优，异步验证 |
| 连接池耗尽 | 服务阻塞 | 监控连接数，动态扩容 |
| Webpack 构建复杂 | 维护成本 | 简化配置，文档说明 |

---

## 文档自检

- [x] 无 TBD 或 TODO 占位符
- [x] 各节内容一致，无矛盾
- [x] 范围明确，可拆分实施
- [x] 需求清晰，无歧义

---

**文档状态**: 待用户审批