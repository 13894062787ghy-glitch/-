"""
SQLite 到 MySQL 数据迁移脚本

使用方法：
1. 安装 PyMySQL: pip install pymysql
2. 配置环境变量:
   set DB_TYPE=mysql
   set DB_HOST=127.0.0.1
   set DB_PORT=3306
   set DB_USER=root
   set DB_PASSWORD=你的密码
   set DB_NAME=management
3. 运行: python migrate_sqlite_to_mysql.py
"""
import os
import sys
import sqlite3
import time

try:
    import pymysql
except ImportError:
    print("错误：未安装 PyMySQL")
    print("请运行: pip install pymysql")
    sys.exit(1)

from db import DB_PATH

MYSQL_CONFIG = {
    'host': os.environ.get('DB_HOST', '127.0.0.1'),
    'port': int(os.environ.get('DB_PORT', '3306')),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'management'),
    'charset': 'utf8mb4',
    'autocommit': False,
}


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


def get_mysql_table_schema(mysql_conn, table_name):
    cur = mysql_conn.cursor()
    try:
        cur.execute(f"DESCRIBE `{table_name}`")
        return cur.fetchall()
    except Exception:
        return None


def sqlite_type_to_mysql(sqlite_type, is_pk=False, col_name=''):
    sqlite_type = (sqlite_type or 'TEXT').upper().strip()
    if is_pk and ('INT' in sqlite_type or 'INTEGER' in sqlite_type):
        return 'INT AUTO_INCREMENT'
    type_map = {
        'INTEGER': 'INT', 'INT': 'INT', 'BIGINT': 'BIGINT',
        'SMALLINT': 'SMALLINT', 'TINYINT': 'TINYINT',
        'REAL': 'DECIMAL(15,2)', 'FLOAT': 'FLOAT', 'DOUBLE': 'DOUBLE',
        'NUMERIC': 'DECIMAL(15,2)', 'DECIMAL': 'DECIMAL(15,2)',
        'TEXT': 'TEXT', 'BLOB': 'BLOB', 'BOOLEAN': 'TINYINT(1)',
    }
    result = 'VARCHAR(255)'
    for sq_type, my_type in type_map.items():
        if sqlite_type.startswith(sq_type):
            result = my_type
            break
    col_lower = col_name.lower()
    if col_lower == 'password':
        result = 'VARCHAR(255)'
    elif col_lower in ['remark', 'description', 'address', 'content',
                       'detail', 'reason', 'note', 'notes']:
        result = 'TEXT'
    elif 'date' in col_lower or 'time' in col_lower or col_lower.endswith('_at'):
        if 'INT' not in result.upper():
            result = 'VARCHAR(30)'
    return result


def create_mysql_table(mysql_conn, table_name, sqlite_columns):
    cur = mysql_conn.cursor()
    col_defs = []
    pk_fields = []
    for col in sqlite_columns:
        col_name = col['name']
        mysql_type = sqlite_type_to_mysql(col['type'], col['pk'], col_name)
        line = f"`{col_name}` {mysql_type}"
        if col['pk']:
            pk_fields.append(col_name)
        if not col['pk'] and col['notnull']:
            line += ' NOT NULL'
        if col['default'] is not None and not col['pk']:
            default = str(col['default'])
            if default.upper() == 'CURRENT_TIMESTAMP':
                line += ' DEFAULT CURRENT_TIMESTAMP'
            elif default.startswith("'") and default.endswith("'"):
                line += f' DEFAULT {default}'
            else:
                try:
                    float(default)
                    line += f' DEFAULT {default}'
                except ValueError:
                    line += f" DEFAULT '{default}'"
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
        return False


def migrate_table(sqlite_conn, mysql_conn, table_name):
    sqlite_cur = sqlite_conn.cursor()
    mysql_cur = mysql_conn.cursor()
    sqlite_columns = get_sqlite_schema(sqlite_conn, table_name)
    if not sqlite_columns:
        print(f"    跳过: 无法获取表结构")
        return 0, 0
    mysql_schema = get_mysql_table_schema(mysql_conn, table_name)
    if mysql_schema is None:
        print(f"    表不存在，正在创建...")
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
                f"INSERT IGNORE INTO `{table_name}` ({col_str}) VALUES ({placeholders})",
                data
            )
            inserted += len(data)
        except Exception as e:
            for row in data:
                try:
                    mysql_cur.execute(
                        f"INSERT IGNORE INTO `{table_name}` ({col_str}) VALUES ({placeholders})",
                        row
                    )
                    inserted += 1
                except Exception:
                    errors += 1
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
    print("  SQLite -> MySQL 数据迁移工具")
    print("=" * 60)
    print()
    if not os.path.exists(DB_PATH):
        print(f"错误：SQLite 数据库文件不存在: {DB_PATH}")
        return 1
    print(f"SQLite 数据库: {DB_PATH}")
    print(f"MySQL: {MYSQL_CONFIG['user']}@{MYSQL_CONFIG['host']}:"
          f"{MYSQL_CONFIG['port']}/{MYSQL_CONFIG['database']}")
    print()
    try:
        sqlite_conn = sqlite3.connect(DB_PATH)
        sqlite_conn.row_factory = sqlite3.Row
        print("OK: SQLite 连接成功")
    except Exception as e:
        print(f"失败: SQLite 连接失败: {e}")
        return 1
    try:
        config = dict(MYSQL_CONFIG)
        db_name = config.pop('database')
        mysql_conn = pymysql.connect(**config)
        mysql_cur = mysql_conn.cursor()
        mysql_cur.execute(
            f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
            f"DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        mysql_cur.execute(f"USE `{db_name}`")
        print(f"OK: MySQL 连接成功，数据库: {db_name}")
    except Exception as e:
        print(f"失败: MySQL 连接失败: {e}")
        print()
        print("请检查：")
        print("  1. MySQL 服务是否启动")
        print("  2. 用户名密码是否正确")
        print("  3. 配置环境变量:")
        print("     set DB_HOST=127.0.0.1")
        print("     set DB_PORT=3306")
        print("     set DB_USER=root")
        print("     set DB_PASSWORD=你的密码")
        print("     set DB_NAME=management")
        sqlite_conn.close()
        return 1
    print()
    tables = get_sqlite_tables(sqlite_conn)
    print(f"共发现 {len(tables)} 张表")
    print()
    print("-" * 60)
    print("  开始迁移")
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
            print(f"    完成: 插入 {inserted} 条, 错误 {errors} 条")
        except Exception as e:
            print(f"    失败: {e}")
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
        print("失败的表:")
        for table, err in failed_tables:
            print(f"  - {table}: {err}")
        print()
    print("迁移完成！")
    print()
    print("下一步：")
    print("  1. 设置环境变量 set DB_TYPE=mysql")
    print("  2. 重启 Flask 应用")
    print("  3. 验证数据完整性")
    sqlite_conn.close()
    mysql_conn.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
