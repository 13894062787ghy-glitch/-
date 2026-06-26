"""
工作流引擎模块 - 可视化审批流程设计
"""
from flask import Blueprint, request, jsonify, session
import models

bp = Blueprint('workflow', __name__, url_prefix='/workflow')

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


# ================ 审批流程定义 ================
@bp.route('/definition/list')
@login_required
def definition_list():
    """流程定义列表"""
    conn = models.get_conn()
    rows = conn.execute('''
        SELECT * FROM workflow_definitions ORDER BY created_at DESC LIMIT 50
    ''').fetchall()
    conn.close()
    return jsonify({'items': [dict(r) for r in rows]})


@bp.route('/definition/<int:did>')
@login_required
def definition_detail(did):
    """流程定义详情（包含节点和连线）"""
    conn = models.get_conn()
    definition = conn.execute('SELECT * FROM workflow_definitions WHERE id=?', (did,)).fetchone()
    if not definition:
        conn.close()
        return jsonify({'error': '流程不存在'}), 404
    nodes = conn.execute('SELECT * FROM workflow_nodes WHERE definition_id=?', (did,)).fetchall()
    lines = conn.execute('SELECT * FROM workflow_lines WHERE definition_id=?', (did,)).fetchall()
    conn.close()
    return jsonify({
        'definition': dict(definition),
        'nodes': [dict(n) for n in nodes],
        'lines': [dict(l) for l in lines]
    })


@bp.route('/definition/save', methods=['POST'])
@admin_required
def save_definition():
    """保存流程定义"""
    data = request.get_json()
    name = data.get('name')
    type_ = data.get('type', 'approval')
    nodes = data.get('nodes', [])
    lines = data.get('lines', [])

    if not name:
        return jsonify({'error': '流程名称不能为空'}), 400

    conn = models.get_conn()
    # 插入/更新定义
    if data.get('id'):
        conn.execute('''
            UPDATE workflow_definitions SET name=?, type=?, updated_at=? WHERE id=?
        ''', (name, type_, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), data['id']))
        def_id = data['id']
        # 删除旧节点和连线
        conn.execute('DELETE FROM workflow_lines WHERE definition_id=?', (def_id,))
        conn.execute('DELETE FROM workflow_nodes WHERE definition_id=?', (def_id,))
    else:
        cur = conn.execute('''
            INSERT INTO workflow_definitions (name, type, status, created_by, created_at)
            VALUES (?, ?, 'draft', ?, ?)
        ''', (name, type_, session.get('user_id'), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        def_id = cur.lastrowid

    # 保存节点
    for n in nodes:
        conn.execute('''
            INSERT INTO workflow_nodes (definition_id, node_id, name, type, assignee, position_x, position_y, config)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (def_id, n.get('id'), n.get('name'), n.get('type'),
              n.get('assignee'), n.get('x', 0), n.get('y', 0), json.dumps(n.get('config', {}))))

    # 保存连线
    for l in lines:
        conn.execute('''
            INSERT INTO workflow_lines (definition_id, line_id, source, target, label, condition)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (def_id, l.get('id'), l.get('source'), l.get('target'),
              l.get('label'), json.dumps(l.get('condition', {}))))

    conn.commit()
    conn.close()
    return jsonify({'success': True, 'id': def_id})


@bp.route('/definition/<int:did>/publish', methods=['POST'])
@admin_required
def publish_definition(did):
    """发布流程"""
    conn = models.get_conn()
    conn.execute("UPDATE workflow_definitions SET status='active', updated_at=? WHERE id=?",
                  (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), did))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


# ================ 审批实例 ================
@bp.route('/instance/list')
@login_required
def instance_list():
    """审批实例列表"""
    user_id = session.get('user_id')
    status = request.args.get('status')
    page = int(request.args.get('page', 1))
    per_page = 20

    conn = models.get_conn()
    conditions = []
    params = []

    # 员工只能看到自己发起的
    if session.get('user_type') != 'admin':
        conditions.append('created_by=?')
        params.append(user_id)
    if status:
        conditions.append('status=?')
        params.append(status)

    where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''
    total = conn.execute(f'SELECT COUNT(*) as c FROM workflow_instances {where}', params).fetchone()['c']
    offset = (page - 1) * per_page
    params.extend([per_page, offset])
    rows = conn.execute(f'''
        SELECT * FROM workflow_instances {where}
        ORDER BY created_at DESC LIMIT ? OFFSET ?
    ''', params).fetchall()
    conn.close()
    return jsonify({'items': [dict(r) for r in rows], 'total': total})


@bp.route('/instance/<int:iid>')
@login_required
def instance_detail(iid):
    """审批实例详情"""
    conn = models.get_conn()
    inst = conn.execute('SELECT * FROM workflow_instances WHERE id=?', (iid,)).fetchone()
    if not inst:
        conn.close()
        return jsonify({'error': '实例不存在'}), 404
    # 审批记录
    records = conn.execute('SELECT * FROM workflow_records WHERE instance_id=? ORDER BY created_at', (iid,)).fetchall()
    conn.close()
    return jsonify({'instance': dict(inst), 'records': [dict(r) for r in records]})


@bp.route('/instance/<int:iid>/action', methods=['POST'])
@login_required
def instance_action(iid):
    """执行审批动作"""
    data = request.get_json()
    action = data.get('action')  # approve / reject / transfer / add_signer
    comment = data.get('comment', '')
    user_id = session.get('user_id')

    conn = models.get_conn()
    inst = conn.execute('SELECT * FROM workflow_instances WHERE id=?', (iid,)).fetchone()
    if not inst:
        conn.close()
        return jsonify({'error': '实例不存在'}), 404

    # 更新实例状态
    new_status = inst['status']
    if action == 'approve':
        new_status = 'approved'
    elif action == 'reject':
        new_status = 'rejected'

    # 记录审批
    conn.execute('''
        INSERT INTO workflow_records (instance_id, user_id, action, comment, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (iid, user_id, action, comment, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

    conn.execute('UPDATE workflow_instances SET status=?, updated_at=? WHERE id=?',
                 (new_status, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), iid))

    conn.commit()
    conn.close()
    return jsonify({'success': True})


from datetime import datetime
import json
