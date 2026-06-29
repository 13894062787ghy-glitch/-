"""
最终版数据迁移脚本 - 正确识别字段类型
"""
import os
import sys
import sqlite3
import time
import re
import pymysql

os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_PORT'] = '3306'
os.environ['DB_USER'] = 'root'
os.environ['DB_PASSWORD'] = 'admin123'
os.environ['DB_NAME'] = 'management'

from db import DB_PATH

MYSQL_CONFIG = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': 'admin123',
    'database': 'management',
    'charset': 'utf8mb4',
    'autocommit': False,
}

# 确定是日期字段的模式（字段名结尾匹配）
DATE_FIELD_SUFFIXES = [
    '_at', '_date', '_time', '_day',
]

# 确定是日期字段的模式（字段名完全匹配）
DATE_FIELD_EXACT = [
    'date', 'time', 'datetime', 'timestamp',
    'created_at', 'updated_at', 'deleted_at',
]

# 确定是浮点/数字字段的模式
NUMERIC_FIELD_PATTERNS = [
    r'^.*_(salary|amount|price|cost|fee|money|total|sum|avg|value|rate|ratio|percent|hours|days|quantity|count|number)$',
    r'^.*_(fund|insurance|tax|deduction|allowance|subsidy|bonus|overtime|performance|seniority|position)$',
]

def get_sqlite_tables(sqlite_conn):
    cur = sqlite_conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )
    return [row[0] for row in cur.fetchall()]

def get_sqlite_schema(sqlite_conn, table_name):
    cur = sqlite_conn.cursor()
    cur.execute(f"PRAGMA table_info({table_name})")
    columns = []
    for row in cur.fetchall():
        columns.append({
            'name': row[1],
            'type': row[2],
            'notnull': bool(row[3]),
            'default': row[4],
            'pk': bool(row[5]),
        })
    return columns

def is_datetime_field(col_name, sqlite_type, default):
    """判断是否是日期时间字段（更严格的判断）"""
    name_lower = col_name.lower()
    
    # SQLite 类型是日期相关的
    type_upper = (sqlite_type or '').upper()
    if type_upper in ['DATE', 'DATETIME', 'TIMESTAMP', 'TIME']:
        return True
    
    # 有 CURRENT_TIMESTAMP 默认值的才是日期时间
    if default and 'CURRENT_TIMESTAMP' in str(default).upper():
        return True
    
    # 以 _at 结尾的
    if name_lower.endswith('_at'):
        return True
    
    # 以 _date 结尾的
    if name_lower.endswith('_date'):
        return True
    
    # 其他情况，即使名字里有 date/time 也不当成日期类型
    # 比如 candidate_name 里有 date，但不是日期字段
    return False

def is_long_text(col_name):
    """判断是否是长文本字段（用 TEXT 类型）"""
    long_text_fields = [
        'remark', 'remarks', 'note', 'notes', 'content', 'description',
        'address', 'detail', 'details', 'reason', 'summary', 'comment',
        'comments', 'body', 'message', 'feedback', 'experience',
        'education', 'work_experience', 'skill', 'skills', 'introduction',
        'self_introduction', 'profile', 'bio',
    ]
    return col_name.lower() in long_text_fields

def is_numeric_field(col_name, sqlite_type):
    """判断是否是数字字段"""
    type_upper = (sqlite_type or '').upper()
    if type_upper in ['INTEGER', 'INT', 'BIGINT', 'SMALLINT', 'TINYINT', 
                      'REAL', 'FLOAT', 'DOUBLE', 'NUMERIC', 'DECIMAL',
                      'BOOLEAN', 'BOOL']:
        return True
    return False

def sqlite_type_to_mysql(col_name, sqlite_type, is_pk=False, default=None):
    """智能转换 SQLite 类型到 MySQL 类型"""
    sqlite_type = (sqlite_type or 'TEXT').upper().strip()
    name_lower = col_name.lower()
    
    # 主键自增
    if is_pk and ('INT' in sqlite_type or 'INTEGER' in sqlite_type):
        return 'INT AUTO_INCREMENT'
    
    # 整型
    if sqlite_type in ['INTEGER', 'INT'] or sqlite_type.startswith('BIGINT'):
        if 'BIGINT' in sqlite_type:
            return 'BIGINT'
        return 'INT'
    
    if sqlite_type.startswith('SMALLINT') or sqlite_type.startswith('TINYINT'):
        return sqlite_type
    
    # 浮点型 - SQLite 的 REAL 对应 MySQL 的 DECIMAL
    if sqlite_type.startswith('REAL') or sqlite_type.startswith('FLOAT') or sqlite_type.startswith('DOUBLE'):
        return 'DECIMAL(15,2)'
    if sqlite_type.startswith('NUMERIC') or sqlite_type.startswith('DECIMAL'):
        return 'DECIMAL(15,2)'
    
    # 布尔型
    if sqlite_type.startswith('BOOLEAN') or sqlite_type.startswith('BOOL'):
        return 'TINYINT(1)'
    
    # BLOB
    if sqlite_type.startswith('BLOB'):
        return 'BLOB'
    
    # 日期时间类型
    if is_datetime_field(col_name, sqlite_type, default):
        return 'DATETIME'
    
    # 文本类型 - 区分长文本和短文本
    if is_long_text(col_name):
        return 'TEXT'
    
    # VARCHAR 类型
    if 'VARCHAR' in sqlite_type or 'CHAR' in sqlite_type:
        return sqlite_type
    
    # 剩下的 TEXT 类型都用 VARCHAR(255)
    return 'VARCHAR(255)'

def has_default_value(mysql_type, default):
    """判断该类型在 MySQL 中是否允许有默认值"""
    mysql_type_upper = mysql_type.upper()
    if 'TEXT' in mysql_type_upper or 'BLOB' in mysql_type_upper or 'JSON' in mysql_type_upper:
        return False
    return True

def create_mysql_table(mysql_conn, table_name, sqlite_columns):
    cur = mysql_conn.cursor()
    col_defs = []
    pk_fields = []
    
    for col in sqlite_columns:
        col_name = col['name']
        default = col['default']
        mysql_type = sqlite_type_to_mysql(col_name, col['type'], col['pk'], default)
        
        line = f"`{col_name}` {mysql_type}"
        
        if col['pk']:
            pk_fields.append(col_name)
        
        if not col['pk'] and col['notnull']:
            line += ' NOT NULL'
        
        # 处理默认值
        if default is not None and not col['pk'] and has_default_value(mysql_type, default):
            default_str = str(default)
            
            # CURRENT_TIMESTAMP 特殊处理
            if default_str.upper() == 'CURRENT_TIMESTAMP':
                if 'DATETIME' in mysql_type.upper() or 'TIMESTAMP' in mysql_type.upper():
                    line += ' DEFAULT CURRENT_TIMESTAMP'
            else:
                # 数字类型默认值
                try:
                    float(default_str)
                    line += f' DEFAULT {default_str}'
                except ValueError:
                    # 字符串类型默认值
                    if default_str.startswith("'") and default_str.endswith("'"):
                        line += f' DEFAULT {default_str}'
                    else:
                        line += f" DEFAULT '{default_str}'"
        
        col_defs.append(line)
    
    if pk_fields:
        pk_str = ', '.join(f'`{f}`' for f in pk_fields)
        col_defs.append(f'PRIMARY KEY ({pk_str})')
    
    create_sql = (
        f"CREATE TABLE IF NOT EXISTS `{table_name}` ("
        f"{', '.join(col_defs)}"
        f") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    )
    
    try:
        cur.execute(create_sql)
        return True
    except Exception as e:
        print(f"    创建表失败: {e}")
        print(f"    SQL: {create_sql[:300]}")
        return False

def migrate_table(sqlite_conn, mysql_conn, table_name):
    sqlite_cur = sqlite_conn.cursor()
    mysql_cur = mysql_conn.cursor()
    sqlite_columns = get_sqlite_schema(sqlite_conn, table_name)
    
    if not sqlite_columns:
        print(f"    跳过: 无法获取表结构")
        return 0, 0
    
    # 先删旧表再重建
    mysql_cur.execute(f"DROP TABLE IF EXISTS `{table_name}`")
    
    print(f"    创建表结构...")
    if not create_mysql_table(mysql_conn, table_name, sqlite_columns):
        return 0, 0
    
    sqlite_cur.execute(f"SELECT COUNT(*) FROM `{table_name}`")
    total = sqlite_cur.fetchone()[0]
    if total == 0:
        print(f"    跳过: 无数据")
        return 0, 0
    
    print(f"    共 {total} 条记录，开始迁移...")
    
    col_names = [col['name'] for col in sqlite_columns]
    col_str = ', '.join(f'`{name}`' for name in col_names)
    placeholders = ', '.join(['%s'] * len(col_names))
    has_autoinc = any(col['pk'] for col in sqlite_columns)
    
    batch_size = 500
    offset = 0
    inserted = 0
    errors = 0
    
    while offset < total:
        sqlite_cur.execute(
            f"SELECT * FROM `{table_name}` LIMIT ? OFFSET ?",
            (batch_size, offset)
        )
        rows = sqlite_cur.fetchall()
        if not rows:
            break
        
        data = []
        for row in rows:
            values = [row[name] for name in col_names]
            data.append(tuple(values))
        
        try:
            mysql_cur.executemany(
                f"INSERT INTO `{table_name}` ({col_str}) VALUES ({placeholders})",
                data
            )
            inserted += len(data)
        except Exception as e:
            # 逐条插入定位问题
            for row in data:
                try:
                    mysql_cur.execute(
                        f"INSERT INTO `{table_name}` ({col_str}) VALUES ({placeholders})",
                        row
                    )
                    inserted += 1
                except Exception as e2:
                    errors += 1
                    if errors <= 3:
                        print(f"    单条失败: {e2}")
        
        offset += len(rows)
        progress = min(offset, total) / total * 100
        print(f"    进度: {min(offset, total)}/{total} ({progress:.1f}%)", end='\r')
    
    print()
    
    if has_autoinc and inserted > 0:
        try:
            mysql_cur.execute(f"SELECT MAX(`id`) FROM `{table_name}`")
            max_id = mysql_cur.fetchone()[0]
            if max_id:
                mysql_cur.execute(f"ALTER TABLE `{table_name}` AUTO_INCREMENT = {max_id + 1}")
        except Exception:
            pass
    
    mysql_conn.commit()
    return inserted, errors

def main():
    print("=" * 60)
    print("  SQLite -> MySQL 数据迁移 (最终版)")
    print("=" * 60)
    print()
    
    print(f"SQLite: {DB_PATH}")
    print(f"MySQL:  root@127.0.0.1:3306/management")
    print()
    
    sqlite_conn = sqlite3.connect(DB_PATH)
    sqlite_conn.row_factory = sqlite3.Row
    print("✓ SQLite 连接成功")
    
    config = dict(MYSQL_CONFIG)
    db_name = config.pop('database')
    mysql_conn = pymysql.connect(**config)
    mysql_cur = mysql_conn.cursor()
    mysql_cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
        f"DEFAULT CHARACTER SET utf8mb4 COLLATE=utf8mb4_unicode_ci"
    )
    mysql_cur.execute(f"USE `{db_name}`")
    print(f"✓ MySQL 连接成功，数据库: {db_name}")
    print()
    
    tables = get_sqlite_tables(sqlite_conn)
    print(f"共发现 {len(tables)} 张表，开始迁移...")
    print()
    print("-" * 60)
    print()
    
    start_time = time.time()
    total_inserted = 0
    total_errors = 0
    success_tables = 0
    failed_tables = []
    
    for i, table in enumerate(tables, 1):
        print(f"[{i}/{len(tables)}] 迁移表: {table}")
        try:
            inserted, errors = migrate_table(sqlite_conn, mysql_conn, table)
            total_inserted += inserted
            total_errors += errors
            if errors == 0:
                success_tables += 1
            else:
                failed_tables.append((table, errors))
            print(f"    ✓ 完成: 插入 {inserted} 条, 错误 {errors} 条")
        except Exception as e:
            print(f"    ✗ 失败: {e}")
            import traceback
            traceback.print_exc()
            failed_tables.append((table, str(e)))
        print()
    
    elapsed = time.time() - start_time
    print("-" * 60)
    print("  迁移完成")
    print("-" * 60)
    print(f"  总表数:      {len(tables)}")
    print(f"  成功表数:    {success_tables}")
    print(f"  失败表数:    {len(failed_tables)}")
    print(f"  总记录数:    {total_inserted}")
    print(f"  总错误数:    {total_errors}")
    print(f"  耗时:        {elapsed:.2f} 秒")
    print()
    
    if failed_tables:
        print("有问题的表:")
        for table, err in failed_tables:
            print(f"  - {table}: {err}")
        print()
    
    sqlite_conn.close()
    mysql_conn.close()
    
    print("迁移完成！")
    return 0

if __name__ == '__main__':
    sys.exit(main())
