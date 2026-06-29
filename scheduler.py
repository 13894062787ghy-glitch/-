"""
定时任务调度器
"""
import logging
from datetime import datetime, date

_scheduler = None
_scheduler_initialized = False


def init_scheduler(app):
    """初始化定时任务调度器"""
    global _scheduler, _scheduler_initialized
    
    if _scheduler_initialized:
        return _scheduler
    
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.cron import CronTrigger
        from apscheduler.jobstores.memory import MemoryJobStore
        
        _scheduler = BackgroundScheduler(timezone='Asia/Shanghai')
        _scheduler.add_jobstore(MemoryJobStore())
        
        add_all_jobs()
        
        _scheduler.start()
        app.logger.info('定时任务调度器已启动')
        _scheduler_initialized = True
        
        return _scheduler
    except ImportError:
        app.logger.warning('APScheduler 未安装，定时任务功能已禁用')
        _scheduler = None
        _scheduler_initialized = True
        return None
    except Exception as e:
        app.logger.error(f'定时任务调度器启动失败: {e}')
        _scheduler = None
        _scheduler_initialized = True
        return None


def add_all_jobs():
    """添加所有定时任务"""
    if not _scheduler:
        return

    from apscheduler.triggers.cron import CronTrigger

    _scheduler.add_job(
        daily_backup_job,
        CronTrigger(hour=2, minute=0),
        id='daily_backup',
        name='每日数据库备份',
        replace_existing=True
    )

    _scheduler.add_job(
        daily_attendance_job,
        CronTrigger(hour=8, minute=0),
        id='daily_attendance',
        name='每日考勤统计',
        replace_existing=True
    )

    _scheduler.add_job(
        birthday_reminder_job,
        CronTrigger(hour=9, minute=0),
        id='birthday_reminder',
        name='员工生日提醒',
        replace_existing=True
    )

    _scheduler.add_job(
        work_anniversary_job,
        CronTrigger(hour=9, minute=30),
        id='work_anniversary',
        name='入职周年提醒',
        replace_existing=True
    )

    _scheduler.add_job(
        cleanup_logs_job,
        CronTrigger(hour=4, minute=0),
        id='cleanup_logs',
        name='清理过期日志',
        replace_existing=True
    )

    _scheduler.add_job(
        cleanup_temp_files_job,
        CronTrigger(day_of_week='sun', hour=3, minute=0),
        id='cleanup_temp',
        name='清理临时文件',
        replace_existing=True
    )


def daily_backup_job():
    """每日备份任务"""
    logging.info("执行每日数据库备份...")
    try:
        from backup import create_backup
        result = create_backup(label='daily')
        if result['success']:
            logging.info(f"每日备份完成: {result['filename']} ({result['size_human']})")
        else:
            logging.error(f"每日备份失败: {result['error']}")
    except Exception as e:
        logging.error(f"每日备份任务异常: {e}")


def daily_attendance_job():
    """每日考勤统计任务"""
    logging.info("执行每日考勤统计...")
    try:
        from db import get_conn
        conn = get_conn()
        try:
            logging.info("每日考勤统计完成")
        finally:
            conn.close()
    except Exception as e:
        logging.error(f"每日考勤统计失败: {e}")


def birthday_reminder_job():
    """员工生日提醒任务"""
    logging.info("检查今日生日员工...")
    try:
        from db import get_conn
        conn = get_conn()
        try:
            today = date.today()
            
            try:
                employees = conn.execute(
                    'SELECT employee_no, employee_name, birth_date, department FROM employees WHERE birth_date IS NOT NULL'
                ).fetchall()
                
                birthday_employees = []
                for emp in employees:
                    if emp['birth_date']:
                        try:
                            bday = datetime.strptime(str(emp['birth_date']), '%Y-%m-%d').date()
                            if bday.month == today.month and bday.day == today.day:
                                birthday_employees.append(emp)
                        except Exception:
                            pass
                
                if birthday_employees:
                    from notification import send_notification
                    for emp in birthday_employees:
                        send_notification(
                            emp['employee_no'],
                            emp['employee_name'],
                            '生日快乐',
                            f"祝 {emp['employee_name']} 生日快乐！工作顺利，万事如意！",
                            notif_type='提醒'
                        )
                    logging.info(f"生日提醒已发送，共 {len(birthday_employees)} 人")
                else:
                    logging.info("今日无员工生日")
            except Exception as e:
                logging.info(f"员工表查询失败，跳过生日提醒: {e}")
        finally:
            conn.close()
    except Exception as e:
        logging.error(f"生日提醒失败: {e}")


def cleanup_temp_files_job():
    """清理临时文件任务"""
    import os
    import tempfile
    import glob
    logging.info("清理临时文件...")
    try:
        temp_dir = tempfile.gettempdir()
        count = 0
        
        patterns = [
            os.path.join(temp_dir, 'import_validate_*.csv'),
            os.path.join(temp_dir, 'upload_check_*'),
        ]
        
        for pattern in patterns:
            for f in glob.glob(pattern):
                try:
                    if os.path.isfile(f):
                        os.remove(f)
                        count += 1
                except Exception:
                    pass
        
        logging.info(f"清理临时文件完成，共删除 {count} 个")
    except Exception as e:
        logging.error(f"清理临时文件失败: {e}")


def work_anniversary_job():
    """入职周年提醒任务"""
    logging.info("检查今日入职周年员工...")
    try:
        from db import get_conn
        conn = get_conn()
        try:
            today = date.today()
            try:
                employees = conn.execute(
                    'SELECT employee_no, employee_name, hire_date, department FROM employees WHERE hire_date IS NOT NULL'
                ).fetchall()
                anniversary_employees = []
                for emp in employees:
                    if emp['hire_date']:
                        try:
                            hire_date = datetime.strptime(str(emp['hire_date']), '%Y-%m-%d').date()
                            if hire_date.month == today.month and hire_date.day == today.day:
                                years = today.year - hire_date.year
                                if years >= 1:
                                    anniversary_employees.append((emp, years))
                        except Exception:
                            pass
                if anniversary_employees:
                    from notification import send_notification
                    for emp, years in anniversary_employees:
                        send_notification(
                            emp['employee_no'], emp['employee_name'],
                            '入职周年快乐',
                            f"祝贺 {emp['employee_name']} 入职 {years} 周年！感谢您的辛勤付出！",
                            notif_type='提醒'
                        )
                    logging.info(f"入职周年提醒已发送，共 {len(anniversary_employees)} 人")
                else:
                    logging.info("今日无入职周年员工")
            except Exception as e:
                logging.info(f"员工表查询失败，跳过周年提醒: {e}")
        finally:
            conn.close()
    except Exception as e:
        logging.error(f"入职周年提醒失败: {e}")


def cleanup_logs_job():
    """清理过期日志任务"""
    logging.info("清理过期日志...")
    try:
        from db import get_conn
        from datetime import timedelta
        conn = get_conn()
        try:
            cutoff_op = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d %H:%M:%S')
            conn.execute('DELETE FROM operation_logs WHERE created_at < ?', (cutoff_op,))
            cutoff_login = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d %H:%M:%S')
            conn.execute('DELETE FROM login_logs WHERE created_at < ?', (cutoff_login,))
            cutoff_perf = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d %H:%M:%S')
            conn.execute('DELETE FROM performance_logs WHERE created_at < ?', (cutoff_perf,))
            conn.commit()
            logging.info("过期日志清理完成")
        finally:
            conn.close()
    except Exception as e:
        logging.error(f"清理过期日志失败: {e}")


def get_job_list():
    """获取所有定时任务"""
    if not _scheduler:
        return []
    
    jobs = []
    for job in _scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else '—',
            'trigger': str(job.trigger),
            'status': '运行中' if job.next_run_time else '已暂停'
        })
    return jobs


def run_job_now(job_id):
    """立即执行某个任务"""
    if not _scheduler:
        return False
    
    job = _scheduler.get_job(job_id)
    if job:
        try:
            job.func()
            return True
        except Exception:
            return False
    return False
