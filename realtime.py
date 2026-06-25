"""
WebSocket 实时消息推送支持
使用 polling 简化实现（无外部依赖）
"""
import json
import time
import threading
from datetime import datetime
from flask import session, request
import models


class RealtimeNotifier:
    """实时消息通知器（基于长轮询）"""

    def __init__(self):
        self._clients = {}  # user_id -> last_check_time
        self._lock = threading.Lock()

    def register(self, user_id):
        """注册客户端"""
        with self._lock:
            self._clients[user_id] = time.time()

    def unregister(self, user_id):
        with self._lock:
            self._clients.pop(user_id, None)

    def poll(self, user_id, since=0):
        """长轮询：检查新消息"""
        conn = models.get_conn()
        try:
            rows = conn.execute('''
                SELECT id, title, content, msg_type, created_at
                FROM messages
                WHERE receiver_id=? AND created_at > ? AND is_read=0
                ORDER BY created_at DESC LIMIT 10
            ''', (user_id, datetime.fromtimestamp(since).strftime('%Y-%m-%d %H:%M:%S'))).fetchall()
        except Exception:
            rows = []
        conn.close()
        return [dict(r) for r in rows]

    def broadcast(self, message):
        """广播通知"""
        with self._lock:
            for user_id in self._clients:
                # 这里可以实现推送给客户端
                pass


realtime = RealtimeNotifier()


def register_realtime_routes(app):
    """注册实时消息路由"""
    @app.route('/api/realtime/poll')
    def api_realtime_poll():
        """长轮询API"""
        if 'user_id' not in session:
            return {'messages': []}, 401
        user_id = session['user_id']
        since = float(request.args.get('since', 0))
        messages = realtime.poll(user_id, since)
        return {'messages': messages, 'timestamp': time.time()}

    @app.route('/api/realtime/heartbeat', methods=['POST'])
    def api_realtime_heartbeat():
        """心跳保活"""
        if 'user_id' in session:
            realtime.register(session['user_id'])
        return {'status': 'ok'}
