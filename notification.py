"""
消息通知模块
"""
import json
from datetime import datetime
from flask import session


def send_notification(receiver_no, receiver_name, title, content, 
                      notif_type='系统', related_type=None, related_id=None):
    """
    发送通知给指定用户
    
    Args:
        receiver_no: 接收者工号
        receiver_name: 接收者姓名
        title: 通知标题
        content: 通知内容
        notif_type: 通知类型
        related_type: 相关类型
        related_id: 相关ID
    """
    import models as db_model
    
    conn = db_model.get_conn()
    try:
        conn.execute('''
            INSERT INTO notifications 
            (receiver_no, receiver_name, type, title, content, related_type, related_id, is_read, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
        ''', (receiver_no, receiver_name, notif_type, title, content, 
              related_type, related_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
    except Exception as e:
        print(f"[notification] 发送通知失败: {e}")
    finally:
        conn.close()


def get_user_notifications(receiver_no, limit=20):
    """获取用户通知列表"""
    import models as db_model
    
    conn = db_model.get_conn()
    try:
        rows = conn.execute('''
            SELECT * FROM notifications 
            WHERE receiver_no = ? 
            ORDER BY created_at DESC 
            LIMIT ?
        ''', (receiver_no, limit)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_unread_count(receiver_no):
    """获取未读通知数量"""
    import models as db_model
    
    conn = db_model.get_conn()
    try:
        result = conn.execute('''
            SELECT COUNT(*) as cnt FROM notifications 
            WHERE receiver_no = ? AND is_read = 0
        ''', (receiver_no,)).fetchone()
        return result['cnt'] if result else 0
    finally:
        conn.close()


def mark_notification_read(receiver_no, notification_id):
    """标记通知已读"""
    import models as db_model
    
    conn = db_model.get_conn()
    try:
        conn.execute('''
            UPDATE notifications SET is_read = 1 
            WHERE receiver_no = ? AND id = ?
        ''', (receiver_no, notification_id))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def mark_all_read(receiver_no):
    """标记全部已读"""
    import models as db_model
    
    conn = db_model.get_conn()
    try:
        conn.execute('''
            UPDATE notifications SET is_read = 1 
            WHERE receiver_no = ?
        ''', (receiver_no,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()
