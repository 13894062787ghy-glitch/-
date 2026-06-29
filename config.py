"""
配置管理模块 - 从环境变量和 .env 文件读取配置
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """应用配置"""

    DB_TYPE = os.environ.get('DB_TYPE', 'sqlite').lower()
    DB_HOST = os.environ.get('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.environ.get('DB_PORT', '3306'))
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'management')

    DB_POOL_SIZE = int(os.environ.get('DB_POOL_SIZE', '20'))
    DB_POOL_MIN = int(os.environ.get('DB_POOL_MIN', '5'))

    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    REDIS_ENABLED = os.environ.get('REDIS_ENABLED', 'false').lower() == 'true'

    SLOW_QUERY_THRESHOLD = float(os.environ.get('SLOW_QUERY_THRESHOLD', '0.5'))

    SECRET_KEY = os.environ.get('SECRET_KEY', os.urandom(32).hex())
    DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    SECURE_COOKIE = os.environ.get('SECURE_COOKIE', 'false').lower() == 'true'
    SESSION_TIMEOUT = int(os.environ.get('SESSION_TIMEOUT', '1800'))


config = Config()
