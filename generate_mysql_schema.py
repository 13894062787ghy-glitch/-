"""
从 SQLite 数据库自动生成 MySQL 建表语句
运行: python generate_mysql_schema.py > models_schema_mysql.py
"""
import sqlite3
import os
import re

DB_PATH = os.path.join(os.path.dirname(__file__), 'management.db')

TYPE_MAP = {
    'INTEGER': 'INT',
    'TEXT': 'VARCHAR(255)',
    'REAL': 'DECIMAL(15,2)',
    'BLOB': 'BLOB',
    'NUMERIC': 'DECIMAL(15,2)',
}


def convert_type(sqlite_type, is_pk=False):
    """将 SQLite 数据类型转换为 MySQL 类型"""
    sqlite_type = sqlite_type.upper().strip()

    if is_pk and ('INT' in sqlite_type or 'INTEGER' in sqlite_type):
        return 'INT AUTO_INCREMENT'

    for sq_type, my_type in TYPE_MAP.items():
        if sqlite_type.startswith(sq_type):
            return my_type

    if 'VARCHAR' in sqlite_type or 'CHAR' in sqlite_type:
        return sqlite_type
    if 'INT' in sqlite_type:
        return 'INT'
    if 'DECIMAL' in sqlite_type or 'FLOAT' in sqlite_type or 'DOUBLE' in sqlite_type:
        return sqlite_type

    return 'TEXT'


def generate_mysql_schema():
    """从 SQLite 数据库读取表结构，生成 MySQL 建表语句"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cur.fetchall()]

    result = []
    result.append('"""')
    result.append('MySQL 数据库建表语句')
    result.append('由 generate_mysql_schema.py 自动生成')
    result.append('"""')
    result.append('')
    result.append('TABLES = {')
    result.append('')

    for table in tables:
        if table == 'sqlite_sequence':
            continue

        cur.execute(f"PRAGMA table_info({table})")
        columns = cur.fetchall()

        cur.execute(f"PRAGMA index_list({table})")
        indexes = cur.fetchall()

        lines = []
        lines.append(f'    "{table}": """')
        lines.append(f'    CREATE TABLE IF NOT EXISTS `{table}` (')

        pk_fields = []
        col_defs = []
        unique_fields = []

        for col in columns:
            col_name = col['name']
            col_type = col['type']
            not_null = col['notnull']
            default = col['dflt_value']
            is_pk = col['pk']

            if is_pk:
                pk_fields.append(col_name)

            mysql_type = convert_type(col_type, is_pk and len(
                [c for c in columns if c['pk']]) == 1)

            # 特殊处理：TEXT 类型的日期字段用 VARCHAR(20)
            if 'DATE' in col_name.upper() or 'TIME' in col_name.upper() or col_name.endswith('_at'):
                if 'INT' not in mysql_type.upper():
                    mysql_type = 'VARCHAR(30)'

            # 特殊处理：password 字段用 VARCHAR(255)
            if col_name == 'password':
                mysql_type = 'VARCHAR(255)'

            # 特殊处理：remark/description/address 等长文本用 TEXT
            long_text_fields = ['remark', 'description', 'address',
                                'content', 'detail', 'reason', 'note', 'notes']
            if col_name.lower() in long_text_fields:
                mysql_type = 'TEXT'

            line = f'        `{col_name}` {mysql_type}'

            if not is_pk and not_null:
                line += ' NOT NULL'

            if default is not None and not is_pk:
                default = str(default)
                if default.startswith("'") and default.endswith("'"):
                    line += f' DEFAULT {default}'
                elif default.upper() == 'CURRENT_TIMESTAMP':
                    line += ' DEFAULT CURRENT_TIMESTAMP'
                else:
                    try:
                        float(default)
                        line += f' DEFAULT {default}'
                    except ValueError:
                        line += f" DEFAULT '{default}'"

            col_defs.append(line)

        # 主键
        if pk_fields:
            pk_str = ', '.join(f'`{f}`' for f in pk_fields)
            col_defs.append(f'        PRIMARY KEY ({pk_str})')

        # 唯一索引
        for idx in indexes:
            if idx['unique']:
                idx_name = idx['name']
                cur.execute(f"PRAGMA index_info({idx_name})")
                idx_cols = cur.fetchall()
                idx_col_names = [c['name'] for c in idx_cols]
                idx_col_str = ', '.join(f'`{c}`' for c in idx_col_names)
                # 跳过 PRIMARY KEY 的索引
                if not idx_name.startswith('sqlite_autoindex'):
                    col_defs.append(
                        f'        UNIQUE KEY `{idx_name}` ({idx_col_str})')

        lines.append(',\n'.join(col_defs))
        lines.append('    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci')
        lines.append('    """,')
        lines.append('')

        result.extend(lines)

    result.append('}')

    conn.close()
    return '\n'.join(result)


if __name__ == '__main__':
    schema = generate_mysql_schema()
    print(schema)
