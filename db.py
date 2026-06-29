"""
数据库抽象层 - 支持 SQLite 和 MySQL 两种数据库
通过环境变量 DB_TYPE 切换，默认使用 SQLite

核心特性：
- 自动转换参数占位符 (? -> %s for MySQL)
- 统一的 Row 对象访问方式（dict-like）
- SQL 方言辅助函数
- 保持与 sqlite3 模块 API 兼容，最小化代码改动
- DBUtils 连接池（MySQL）
- 慢查询监控
"""
import os
import re
import time
import logging
import sqlite3

from config import config

DB_TYPE = config.DB_TYPE

if DB_TYPE == 'mysql':
    try:
        import pymysql
        import pymysql.cursors
        from dbutils.pooled_db import PooledDB
        HAS_MYSQL = True
    except ImportError:
        HAS_MYSQL = False
else:
    HAS_MYSQL = False

DB_PATH = os.path.join(os.path.dirname(__file__), 'management.db')

MYSQL_CONFIG = {
    'host': config.DB_HOST,
    'port': config.DB_PORT,
    'user': config.DB_USER,
    'password': config.DB_PASSWORD,
    'database': config.DB_NAME,
    'charset': 'utf8mb4',
    'autocommit': False,
}

_mysql_pool = None


def _init_mysql_pool():
    """初始化 MySQL 连接池"""
    global _mysql_pool
    if _mysql_pool is None and HAS_MYSQL:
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


LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

slow_query_logger = logging.getLogger('slow_query')
slow_query_logger.setLevel(logging.WARNING)
if not slow_query_logger.handlers:
    handler = logging.FileHandler(
        os.path.join(LOG_DIR, 'slow_query.log'),
        encoding='utf-8'
    )
    handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(message)s'
    ))
    slow_query_logger.addHandler(handler)


def log_slow_query(sql, params, duration):
    """记录慢查询"""
    if duration > config.SLOW_QUERY_THRESHOLD:
        sql_short = sql[:300] if len(sql) > 300 else sql
        slow_query_logger.warning(
            f"[{duration:.3f}s] {sql_short} | params: {params}"
        )


class MySQLRow:
    """模拟 sqlite3.Row 的行为，支持 dict 方式访问"""

    def __init__(self, cursor, row):
        self._fields = [desc[0] for desc in cursor.description] if cursor.description else []
        self._values = row
        self._dict = dict(zip(self._fields, self._values)) if row else {}

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._values[key]
        return self._dict[key]

    def __getattr__(self, name):
        try:
            return self._dict[name]
        except KeyError:
            raise AttributeError(name)

    def keys(self):
        return self._fields

    def __iter__(self):
        return iter(self._dict.items())

    def __contains__(self, key):
        return key in self._dict

    def get(self, key, default=None):
        return self._dict.get(key, default)

    def __len__(self):
        return len(self._values)

    def __repr__(self):
        return repr(self._dict)

    def __bool__(self):
        return bool(self._values)


def _convert_sqlite_sql_to_mysql(sql):
    """
    将 SQLite 风格的 SQL 转换为 MySQL 风格
    处理：
    - ? -> %s (参数占位符)
    - strftime 函数转换
    - date/datetime 函数转换
    - IFNULL 兼容（两者都支持，跳过）
    - CURRENT_TIMESTAMP 兼容（两者都支持，跳过）
    """
    # 参数占位符转换
    sql = sql.replace('?', '%s')

    # strftime('%Y', field) -> YEAR(field)
    sql = re.sub(
        r"strftime\(\s*['\"]%Y['\"]\s*,\s*([^)]+)\s*\)",
        r"YEAR(\1)",
        sql,
        flags=re.IGNORECASE
    )

    # strftime('%m', field) -> MONTH(field)
    sql = re.sub(
        r"strftime\(\s*['\"]%m['\"]\s*,\s*([^)]+)\s*\)",
        r"MONTH(\1)",
        sql,
        flags=re.IGNORECASE
    )

    # strftime('%d', field) -> DAY(field)
    sql = re.sub(
        r"strftime\(\s*['\"]%d['\"]\s*,\s*([^)]+)\s*\)",
        r"DAY(\1)",
        sql,
        flags=re.IGNORECASE
    )

    # strftime('%Y-%m', field) -> DATE_FORMAT(field, '%Y-%m')
    sql = re.sub(
        r"strftime\(\s*['\"]%Y-%m['\"]\s*,\s*([^)]+)\s*\)",
        r"DATE_FORMAT(\1, '%Y-%m')",
        sql,
        flags=re.IGNORECASE
    )

    # strftime('%Y-%m-%d', field) -> DATE(field)
    sql = re.sub(
        r"strftime\(\s*['\"]%Y-%m-%d['\"]\s*,\s*([^)]+)\s*\)",
        r"DATE(\1)",
        sql,
        flags=re.IGNORECASE
    )

    # date('now', '-30 days') -> DATE_SUB(CURDATE(), INTERVAL 30 DAY)
    # date('now', '+7 days') -> DATE_ADD(CURDATE(), INTERVAL 7 DAY)
    def _replace_date_modifier(match):
        modifier = match.group(1).strip().strip("'").strip('"')
        if modifier.startswith('-') or modifier.startswith('+'):
            sign = modifier[0]
            rest = modifier[1:].strip()
            parts = rest.split()
            if len(parts) >= 2:
                num = parts[0]
                unit = parts[1].upper()
                if unit.endswith('S'):
                    unit = unit[:-1]
                if sign == '-':
                    return f"DATE_SUB(CURDATE(), INTERVAL {num} {unit})"
                else:
                    return f"DATE_ADD(CURDATE(), INTERVAL {num} {unit})"
        return match.group(0)
    
    sql = re.sub(
        r"date\(\s*['\"]now['\"]\s*,\s*(['\"][^'\"]+['\"])\s*\)",
        _replace_date_modifier,
        sql,
        flags=re.IGNORECASE
    )
    
    # date(field, '-30 days') -> DATE_SUB(field, INTERVAL 30 DAY)
    def _replace_date_field_modifier(match):
        field = match.group(1)
        modifier = match.group(2).strip().strip("'").strip('"')
        if modifier.startswith('-') or modifier.startswith('+'):
            sign = modifier[0]
            rest = modifier[1:].strip()
            parts = rest.split()
            if len(parts) >= 2:
                num = parts[0]
                unit = parts[1].upper()
                if unit.endswith('S'):
                    unit = unit[:-1]
                if sign == '-':
                    return f"DATE_SUB({field}, INTERVAL {num} {unit})"
                else:
                    return f"DATE_ADD({field}, INTERVAL {num} {unit})"
        return match.group(0)
    
    sql = re.sub(
        r"date\(\s*([^,'\"]+?)\s*,\s*(['\"][^'\"]+['\"])\s*\)",
        _replace_date_field_modifier,
        sql,
        flags=re.IGNORECASE
    )
    
    # date('now') -> CURDATE()
    sql = re.sub(
        r"date\(\s*['\"]now['\"]\s*\)",
        r"CURDATE()",
        sql,
        flags=re.IGNORECASE
    )
    
    # datetime('now') -> NOW()
    sql = re.sub(
        r"datetime\(\s*['\"]now['\"]\s*\)",
        r"NOW()",
        sql,
        flags=re.IGNORECASE
    )

    # RANDOM() -> RAND()
    sql = re.sub(
        r"\bRANDOM\(\)",
        "RAND()",
        sql,
        flags=re.IGNORECASE
    )

    return sql


class MySQLCursorWrapper:
    """MySQL 游标包装器，兼容 sqlite3 的 API 风格"""

    def __init__(self, cursor):
        self._cursor = cursor

    def execute(self, sql, params=None):
        sql = _convert_sqlite_sql_to_mysql(sql)
        start = time.time()
        if params is None:
            self._cursor.execute(sql)
        else:
            self._cursor.execute(sql, params)
        duration = time.time() - start
        log_slow_query(sql, params, duration)
        return self

    def executemany(self, sql, seq_of_params):
        sql = _convert_sqlite_sql_to_mysql(sql)
        start = time.time()
        self._cursor.executemany(sql, seq_of_params)
        duration = time.time() - start
        log_slow_query(sql, f"{len(seq_of_params)} rows", duration)
        return self

    def fetchone(self):
        row = self._cursor.fetchone()
        if row is None:
            return None
        return MySQLRow(self._cursor, row)

    def fetchall(self):
        rows = self._cursor.fetchall()
        return [MySQLRow(self._cursor, row) for row in rows]

    def fetchmany(self, size=None):
        if size is None:
            size = self._cursor.arraysize
        rows = self._cursor.fetchmany(size)
        return [MySQLRow(self._cursor, row) for row in rows]

    @property
    def lastrowid(self):
        return self._cursor.lastrowid

    @property
    def rowcount(self):
        return self._cursor.rowcount

    @property
    def description(self):
        return self._cursor.description

    def close(self):
        self._cursor.close()

    def __iter__(self):
        return self

    def __next__(self):
        row = self._cursor.fetchone()
        if row is None:
            raise StopIteration
        return MySQLRow(self._cursor, row)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class MySQLConnectionWrapper:
    """MySQL 连接包装器，兼容 sqlite3 的 API 风格"""

    def __init__(self, connection):
        self._conn = connection

    def cursor(self):
        return MySQLCursorWrapper(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def executemany(self, sql, seq_of_params):
        cur = self.cursor()
        cur.executemany(sql, seq_of_params)
        return cur

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        self.close()

    @property
    def row_factory(self):
        return None

    @row_factory.setter
    def row_factory(self, value):
        pass

    @property
    def autocommit(self):
        return self._conn.autocommit

    @autocommit.setter
    def autocommit(self, value):
        self._conn.autocommit = value


def get_conn():
    """
    获取数据库连接
    - SQLite: 返回原生 sqlite3.Connection
    - MySQL: 从连接池获取连接，返回 MySQLConnectionWrapper
    """
    if DB_TYPE == 'mysql':
        if not HAS_MYSQL:
            raise ImportError(
                "\n"
                "╔══════════════════════════════════════════════════════════╗\n"
                "║  未安装 PyMySQL 驱动                                    ║\n"
                "╠══════════════════════════════════════════════════════════╣\n"
                "║  请运行以下命令安装：                                   ║\n"
                "║     pip install pymysql DBUtils                         ║\n"
                "║                                                         ║\n"
                "║  或使用 SQLite（默认）：                                ║\n"
                "║     set DB_TYPE=sqlite                                 ║\n"
                "╚══════════════════════════════════════════════════════════╝\n"
            )
        pool = _init_mysql_pool()
        conn = pool.connection()
        return MySQLConnectionWrapper(conn)
    else:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn


# ================ SQL 方言辅助函数 ================

def sql_year(field):
    """提取年份的SQL表达式"""
    if DB_TYPE == 'mysql':
        return f"YEAR({field})"
    return f"strftime('%Y', {field})"


def sql_month(field):
    """提取月份的SQL表达式"""
    if DB_TYPE == 'mysql':
        return f"MONTH({field})"
    return f"strftime('%m', {field})"


def sql_day(field):
    """提取日期部分的SQL表达式 (YYYY-MM-DD)"""
    if DB_TYPE == 'mysql':
        return f"DATE({field})"
    return f"date({field})"


def sql_now():
    """当前时间表达式"""
    if DB_TYPE == 'mysql':
        return "NOW()"
    return "datetime('now')"


def sql_date():
    """当前日期表达式"""
    if DB_TYPE == 'mysql':
        return "CURDATE()"
    return "date('now')"


def sql_concat(*parts):
    """字符串拼接"""
    if DB_TYPE == 'mysql':
        return f"CONCAT({', '.join(parts)})"
    return ' || '.join(parts)


def sql_random():
    """随机排序"""
    if DB_TYPE == 'mysql':
        return "RAND()"
    return "RANDOM()"


def sql_limit_offset(limit, offset=0):
    """LIMIT/OFFSET 子句（两种数据库语法相同）"""
    return f"LIMIT {limit} OFFSET {offset}"


# ================ 数据库工具函数 ================

def list_tables():
    """列出所有表名"""
    conn = get_conn()
    cur = conn.cursor()
    if DB_TYPE == 'mysql':
        cur.execute("SHOW TABLES")
        tables = [row[0] for row in cur.fetchall()]
    else:
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cur.fetchall()]
    conn.close()
    return tables


def table_exists(table_name):
    """检查表是否存在"""
    conn = get_conn()
    cur = conn.cursor()
    if DB_TYPE == 'mysql':
        cur.execute("SHOW TABLES LIKE %s", (table_name,))
        exists = cur.fetchone() is not None
    else:
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,))
        exists = cur.fetchone() is not None
    conn.close()
    return exists


def get_table_info(table_name):
    """获取表结构信息"""
    conn = get_conn()
    cur = conn.cursor()
    if DB_TYPE == 'mysql':
        cur.execute(f"DESCRIBE `{table_name}`")
        columns = []
        for row in cur.fetchall():
            columns.append({
                'name': row[0],
                'type': row[1],
                'nullable': row[2] == 'YES',
                'key': row[3],
                'default': row[4],
                'extra': row[5],
            })
    else:
        cur.execute(f"PRAGMA table_info({table_name})")
        columns = []
        for row in cur.fetchall():
            columns.append({
                'name': row[1],
                'type': row[2],
                'nullable': not row[3],
                'default': row[4],
                'pk': bool(row[5]),
            })
    conn.close()
    return columns


def count_rows(table_name):
    """统计表行数"""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cur.fetchone()[0]
    conn.close()
    return count
