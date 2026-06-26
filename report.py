"""
报表自定义模块
"""
from flask import Blueprint, request, jsonify, session, send_file
from datetime import datetime
import io
import csv

bp = Blueprint('report', __name__, url_prefix='/report')

def login_required(f):
    from functools import wraps
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': '请先登录'}), 401
        return f(*args, **kwargs)
    return wrap


# 报表模板
REPORT_TEMPLATES = {
    'salary': {
        'name': '工资明细表',
        'columns': [
            {'key': 'employee_no', 'label': '工号', 'width': 12},
            {'key': 'employee_name', 'label': '姓名', 'width': 10},
            {'key': 'department', 'label': '部门', 'width': 12},
            {'key': 'base_salary', 'label': '基本工资', 'width': 12},
            {'key': 'overtime_pay', 'label': '加班费', 'width': 10},
            {'key': 'bonus', 'label': '奖金', 'width': 10},
            {'key': 'total_salary', 'label': '应发工资', 'width': 12},
            {'key': 'tax', 'label': '个税', 'width': 10},
            {'key': 'social_security', 'label': '社保', 'width': 10},
            {'key': 'net_salary', 'label': '实发工资', 'width': 12},
        ],
        'filters': ['year', 'month', 'department']
    },
    'attendance': {
        'name': '考勤汇总表',
        'columns': [
            {'key': 'employee_no', 'label': '工号', 'width': 12},
            {'key': 'employee_name', 'label': '姓名', 'width': 10},
            {'key': 'department', 'label': '部门', 'width': 12},
            {'key': 'normal_days', 'label': '正常', 'width': 8},
            {'key': 'late_days', 'label': '迟到', 'width': 8},
            {'key': 'early_leave', 'label': '早退', 'width': 8},
            {'key': 'absent_days', 'label': '缺勤', 'width': 8},
            {'key': 'overtime_hours', 'label': '加班(小时)', 'width': 10},
        ],
        'filters': ['year', 'month', 'department']
    }
}


@bp.route('/templates')
@login_required
def list_templates():
    """报表模板列表"""
    user_id = session.get('user_id')
    conn = models.get_conn()
    # 获取用户自定义模板
    custom = conn.execute('SELECT * FROM report_templates WHERE user_id=? OR user_id IS NULL ORDER BY name', (user_id,)).fetchall()
    conn.close()
    return jsonify({'items': [dict(r) for r in custom]})


@bp.route('/templates/save', methods=['POST'])
@login_required
def save_template():
    """保存自定义模板"""
    data = request.get_json()
    name = data.get('name')
    report_type = data.get('report_type')
    columns = data.get('columns', [])
    filters = data.get('filters', [])
    is_default = data.get('is_default', False)

    if not name or not report_type:
        return jsonify({'error': '参数不完整'}), 400

    conn = models.get_conn()
    cur = conn.execute('''
        INSERT INTO report_templates (name, report_type, columns, filters, is_default, user_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (name, report_type, json.dumps(columns), json.dumps(filters),
          1 if is_default else 0, session.get('user_id'),
          datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit()
    tid = cur.lastrowid
    conn.close()
    return jsonify({'success': True, 'id': tid})


@bp.route('/templates/<int:tid>')
@login_required
def get_template(tid):
    """获取模板"""
    conn = models.get_conn()
    tpl = conn.execute('SELECT * FROM report_templates WHERE id=?', (tid,)).fetchone()
    conn.close()
    if not tpl:
        return jsonify({'error': '模板不存在'}), 404
    return jsonify(dict(tpl))


@bp.route('/generate', methods=['POST'])
@login_required
def generate_report():
    """生成报表"""
    data = request.get_json()
    report_type = data.get('report_type')
    columns = data.get('columns', [])
    filters = data.get('filters', {})
    export_format = data.get('format', 'csv')  # csv / xlsx

    if not report_type:
        return jsonify({'error': '报表类型不能为空'}), 400

    # 获取数据
    conn = models.get_conn()
    try:
        if report_type == 'salary':
            sql = 'SELECT * FROM salary_info WHERE 1=1'
            params = []
            if filters.get('year'):
                sql += ' AND salary_year=?'
                params.append(filters['year'])
            if filters.get('month'):
                sql += ' AND salary_month=?'
                params.append(filters['month'])
            rows = conn.execute(sql, params).fetchall()
        elif report_type == 'attendance':
            sql = 'SELECT * FROM attendance_records WHERE 1=1'
            params = []
            if filters.get('year'):
                sql += ' AND substr(record_date,1,4)=?'
                params.append(filters['year'])
            if filters.get('month'):
                sql += ' AND substr(record_date,6,2)=?'
                params.append(f'{filters["month"]:02d}')
            rows = conn.execute(sql, params).fetchall()
        else:
            rows = []
    except Exception:
        rows = []
    conn.close()

    # 导出
    if export_format == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        # 表头
        headers = [c.get('label', c.get('key', '')) for c in columns] if columns else [r.keys() for r in rows[:1]][0]
        writer.writerow(headers)
        # 数据
        for r in rows:
            row_data = [(r.get(c.get('key', ''), '') or '') for c in columns] if columns else r.values()
            writer.writerow(row_data)
        # BOM
        output.seek(0)
        bom = '\ufeff'.encode('utf-8')
        return send_file(io.BytesIO(bom + output.getvalue().encode('utf-8')),
                         mimetype='text/csv', as_attachment=True,
                         download_name=f'{report_type}_{datetime.now().strftime("%Y%m%d")}.csv')
    else:
        return jsonify({'data': [dict(r) for r in rows], 'count': len(rows)})


import models
import json
