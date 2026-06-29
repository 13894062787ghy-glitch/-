"""
MySQL 模式启动脚本
"""
import os
import sys

os.environ['DB_TYPE'] = 'mysql'
os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_PORT'] = '3306'
os.environ['DB_USER'] = 'root'
os.environ['DB_PASSWORD'] = 'admin123'
os.environ['DB_NAME'] = 'management'
os.environ['FLASK_DEBUG'] = 'False'

from app import app

if __name__ == '__main__':
    print("=" * 60)
    print("  工资管理系统 - MySQL 模式")
    print("=" * 60)
    print(f"  数据库: MySQL ({os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']})")
    print(f"  访问地址: http://127.0.0.1:5000")
    print("=" * 60)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=False)
