"""
Webhook通知模块 - 消息推送集成
"""
from flask import Blueprint, request, jsonify, session
import urllib.request
import urllib.parse
import json
from datetime import datetime

bp = Blueprint('webhook', __name__, url_prefix='/api/webhook')

def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': '请先登录'}), 401
        return f(*args, **kwargs)
    return wrap

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session or session.get('user_type') != 'admin':
            return jsonify({'error': '权限不足'}), 403
        return f(*args, **kwargs)
    return wrap


# Webhook配置
WEBHOOK_CONFIGS = {}


@bp.route('/config', methods=['GET', 'POST'])
@admin_required
def webhook_config():
    """Webhook配置"""
    conn = models.get_conn()
    if request.method == 'POST':
        data = request.get_json()
        name = data.get('name')
        url = data.get('url')
        secret = data.get('secret', '')
        events = data.get('events', [])

        if not name or not url:
            return jsonify({'error': '名称和URL不能为空'}), 400

        # 保存到数据库
        conn.execute('''
            INSERT OR REPLACE INTO webhook_configs (name, url, secret, events, updated_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, url, secret, json.dumps(events), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
        return jsonify({'success': True})

    rows = conn.execute('SELECT * FROM webhook_configs').fetchall()
    conn.close()
    return jsonify({'items': [dict(r) for r in rows]})


@bp.route('/test', methods=['POST'])
@admin_required
def test_webhook():
    """测试Webhook"""
    data = request.get_json()
    url = data.get('url')
    if not url:
        return jsonify({'error': 'URL不能为空'}), 400

    payload = {
        'event': 'test',
        'message': '这是一条测试消息',
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'system': '智臻管理平台'
    }

    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return jsonify({'success': True, 'status': resp.status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


def trigger_webhook(event, data):
    """触发Webhook"""
    conn = models.get_conn()
    rows = conn.execute('SELECT * FROM webhook_configs').fetchall()
    conn.close()

    for row in rows:
        events = json.loads(row.get('events', '[]'))
        if event not in events:
            continue

        url = row['url']
        secret = row.get('secret', '')
        payload = {
            'event': event,
            'data': data,
            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        # 后台异步发送（避免阻塞）
        import threading
        def send():
            try:
                body = json.dumps(payload)
                headers = {'Content-Type': 'application/json'}
                if secret:
                    import hashlib, hmac
                    signature = hmac.new(secret.encode(), body.encode(), hashlib.sha256).hexdigest()
                    headers['X-Signature'] = signature
                req = urllib.request.Request(url, data=body.encode('utf-8'), headers=headers)
                urllib.request.urlopen(req, timeout=10)
            except Exception as e:
                import models
                conn = models.get_conn()
                conn.execute('''
                    INSERT INTO webhook_logs (config_id, event, status, error, created_at)
                    VALUES (?, ?, 'failed', ?, ?)
                ''', (row['id'], event, str(e), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                conn.commit()
                conn.close()

        t = threading.Thread(target=send)
        t.start()


import models
