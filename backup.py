"""
数据库备份与恢复模块
"""
import os
import time
import shutil
import subprocess
from datetime import datetime, timedelta


BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backups')
BACKUP_RETENTION_DAYS = 30


def ensure_backup_dir():
    """确保备份目录存在"""
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
    return BACKUP_DIR


def get_backup_list():
    """获取备份列表"""
    ensure_backup_dir()
    backups = []
    
    sqlite_files = [f for f in os.listdir(BACKUP_DIR) if f.startswith('backup_') and f.endswith('.db')]
    sql_files = [f for f in os.listdir(BACKUP_DIR) if f.startswith('backup_') and f.endswith('.sql')]
    
    all_files = sqlite_files + sql_files
    
    for f in all_files:
        path = os.path.join(BACKUP_DIR, f)
        stat = os.stat(path)
        try:
            time_part = f.replace('backup_', '').replace('.db', '').replace('.sql', '')
            if '_' in time_part:
                time_str = time_part.split('_')[0] + '_' + time_part.split('_')[1]
            else:
                time_str = time_part
            backup_time = datetime.strptime(time_str, '%Y%m%d_%H%M%S')
        except Exception:
            backup_time = datetime.fromtimestamp(stat.st_mtime)
        
        backups.append({
            'filename': f,
            'path': path,
            'size': stat.st_size,
            'size_human': format_size(stat.st_size),
            'created_at': backup_time.strftime('%Y-%m-%d %H:%M:%S'),
            'timestamp': stat.st_mtime,
            'type': 'sqlite' if f.endswith('.db') else 'mysql'
        })
    
    backups.sort(key=lambda x: x['timestamp'], reverse=True)
    return backups


def format_size(size):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def create_backup(label=''):
    """
    创建数据库备份
    
    Args:
        label: 备份标签（可选）
    
    Returns:
        dict: {success, filename, error, path}
    """
    ensure_backup_dir()
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    if label:
        filename = f"backup_{timestamp}_{label}.db"
    else:
        filename = f"backup_{timestamp}.db"
    
    backup_path = os.path.join(BACKUP_DIR, filename)
    
    try:
        from config import config
        
        if config.DB_TYPE == 'mysql':
            filename = filename.replace('.db', '.sql')
            backup_path = os.path.join(BACKUP_DIR, filename)
            
            env = os.environ.copy()
            env['MYSQL_PWD'] = config.DB_PASSWORD

            cmd = [
                'mysqldump',
                '-h', config.DB_HOST,
                '-P', str(config.DB_PORT),
                '-u', config.DB_USER,
                config.DB_NAME,
                '--default-character-set=utf8mb4',
                '--single-transaction',
            ]

            with open(backup_path, 'w', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, env=env)
            
            if result.returncode != 0:
                error_msg = result.stderr.decode('utf-8', errors='ignore')
                return {'success': False, 'error': f'mysqldump 失败: {error_msg}'}
        else:
            from db import DB_PATH
            if os.path.exists(DB_PATH):
                shutil.copy2(DB_PATH, backup_path)
            else:
                return {'success': False, 'error': 'SQLite 数据库文件不存在'}
        
        cleanup_old_backups()
        
        size = os.path.getsize(backup_path)
        return {
            'success': True,
            'filename': filename,
            'path': backup_path,
            'size': size,
            'size_human': format_size(size)
        }
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


def restore_backup(backup_filename):
    """
    恢复数据库备份
    
    Args:
        backup_filename: 备份文件名
    
    Returns:
        dict: {success, error}
    """
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    
    if not os.path.exists(backup_path):
        return {'success': False, 'error': '备份文件不存在'}
    
    try:
        from config import config
        
        if config.DB_TYPE == 'mysql':
            env = os.environ.copy()
            env['MYSQL_PWD'] = config.DB_PASSWORD

            cmd = [
                'mysql',
                '-h', config.DB_HOST,
                '-P', str(config.DB_PORT),
                '-u', config.DB_USER,
                config.DB_NAME
            ]

            with open(backup_path, 'r', encoding='utf-8') as f:
                result = subprocess.run(cmd, stdin=f, stderr=subprocess.PIPE, env=env)
            
            if result.returncode != 0:
                error_msg = result.stderr.decode('utf-8', errors='ignore')
                return {'success': False, 'error': f'mysql 恢复失败: {error_msg}'}
        else:
            from db import DB_PATH
            dest = DB_PATH
            
            backup_current = os.path.join(
                BACKUP_DIR, 
                f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            )
            if os.path.exists(dest):
                shutil.copy2(dest, backup_current)
            
            shutil.copy2(backup_path, dest)
        
        return {'success': True}
    
    except Exception as e:
        return {'success': False, 'error': str(e)}


def delete_backup(backup_filename):
    """删除备份"""
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    if os.path.exists(backup_path):
        os.remove(backup_path)
        return True
    return False


def cleanup_old_backups():
    """清理过期备份"""
    ensure_backup_dir()
    cutoff = datetime.now() - timedelta(days=BACKUP_RETENTION_DAYS)
    
    for f in os.listdir(BACKUP_DIR):
        if f.startswith('backup_') and (f.endswith('.sql') or f.endswith('.db')):
            path = os.path.join(BACKUP_DIR, f)
            stat = os.stat(path)
            if datetime.fromtimestamp(stat.st_mtime) < cutoff:
                try:
                    os.remove(path)
                except Exception:
                    pass


def download_backup(backup_filename):
    """获取备份文件路径用于下载"""
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    if os.path.exists(backup_path):
        return backup_path
    return None
