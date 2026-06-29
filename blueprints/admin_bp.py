"""
管理蓝图 - 备份、调度器、导入校验等管理功能
"""
import os
import tempfile
from flask import Blueprint, render_template, request, jsonify, session
import backup
from security import csrf as csrf_protect, OperationLogger
from blueprints._common import login_required, admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/backup')
@login_required
@admin_required
def system_backup():
    backups = backup.get_backup_list()
    from scheduler import get_job_list
    jobs = get_job_list()
    return render_template('system_backup.html', backups=backups, jobs=jobs)


@admin_bp.route('/api/backup/create', methods=['POST'])
@login_required
@admin_required
def api_backup_create():
    if csrf_protect:
        token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
        if not csrf_protect.validate_token(token):
            return jsonify({'success': False, 'message': 'CSRF token invalid'}), 403

    label = request.form.get('label', '').strip()
    result = backup.create_backup(label=label)
    if result['success']:
        OperationLogger.log(
            session.get('user_id'), session.get('username'),
            '创建备份', '系统备份', detail=f"创建备份: {result['filename']}"
        )
        return jsonify({'success': True, 'message': '备份创建成功', 'backup': result})
    else:
        return jsonify({'success': False, 'message': result['error']})


@admin_bp.route('/api/backup/restore', methods=['POST'])
@login_required
@admin_required
def api_backup_restore():
    if csrf_protect:
        token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
        if not csrf_protect.validate_token(token):
            return jsonify({'success': False, 'message': 'CSRF token invalid'}), 403

    filename = request.form.get('filename', '').strip()
    if not filename:
        return jsonify({'success': False, 'message': '请指定备份文件'})

    if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
        return jsonify({'success': False, 'message': '非法的文件名'})

    from backup import BACKUP_DIR
    if not os.path.exists(os.path.join(BACKUP_DIR, filename)):
        return jsonify({'success': False, 'message': '备份文件不存在'})

    result = backup.restore_backup(filename)
    if result['success']:
        OperationLogger.log(
            session.get('user_id'), session.get('username'),
            '恢复备份', '系统备份', detail=f"恢复备份: {filename}"
        )
        return jsonify({'success': True, 'message': '备份恢复成功'})
    else:
        return jsonify({'success': False, 'message': result['error']})


@admin_bp.route('/api/backup/delete', methods=['POST'])
@login_required
@admin_required
def api_backup_delete():
    if csrf_protect:
        token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
        if not csrf_protect.validate_token(token):
            return jsonify({'success': False, 'message': 'CSRF token invalid'}), 403

    filename = request.form.get('filename', '').strip()
    if not filename:
        return jsonify({'success': False, 'message': '请指定备份文件'})

    if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
        return jsonify({'success': False, 'message': '非法的文件名'})

    if backup.delete_backup(filename):
        OperationLogger.log(
            session.get('user_id'), session.get('username'),
            '删除备份', '系统备份', detail=f"删除备份: {filename}"
        )
        return jsonify({'success': True, 'message': '备份已删除'})
    else:
        return jsonify({'success': False, 'message': '删除失败'})


@admin_bp.route('/api/backup/download/<filename>')
@login_required
@admin_required
def api_backup_download(filename):
    if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
        return jsonify({'success': False, 'message': '非法的文件名'}), 400

    path = backup.download_backup(filename)
    if path and os.path.exists(path):
        OperationLogger.log(
            session.get('user_id'), session.get('username'),
            '下载备份', '系统备份', detail=f"下载备份: {filename}"
        )
        from flask import send_file
        return send_file(path, as_attachment=True, download_name=filename)
    else:
        return jsonify({'success': False, 'message': '备份文件不存在'}), 404


@admin_bp.route('/api/scheduler/run', methods=['POST'])
@login_required
@admin_required
def api_scheduler_run():
    if csrf_protect:
        token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
        if not csrf_protect.validate_token(token):
            return jsonify({'success': False, 'message': 'CSRF token invalid'}), 403

    job_id = request.form.get('job_id', '').strip()
    if not job_id:
        return jsonify({'success': False, 'message': '请指定任务ID'})

    from scheduler import run_job_now
    if run_job_now(job_id):
        OperationLogger.log(
            session.get('user_id'), session.get('username'),
            '执行定时任务', '系统调度', detail=f"手动执行任务: {job_id}"
        )
        return jsonify({'success': True, 'message': '任务执行完成'})
    else:
        return jsonify({'success': False, 'message': '任务执行失败'})


@admin_bp.route('/api/import/validate', methods=['POST'])
@login_required
@admin_required
def api_import_validate():
    if csrf_protect:
        token = request.headers.get('X-CSRF-Token') or request.form.get('csrf_token')
        if not csrf_protect.validate_token(token):
            return jsonify({'success': False, 'message': 'CSRF token invalid'}), 403

    template_type = request.form.get('template_type', 'salary').strip()

    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '请选择文件'})

    file = request.files['file']
    if not file.filename:
        return jsonify({'success': False, 'message': '请选择文件'})

    suffix = os.path.splitext(file.filename)[1]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        file.save(tmp.name)
        tmp.close()

        from import_validator import validate_import
        result = validate_import(tmp.name, template_type)
        result['success'] = True
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': f'校验失败: {str(e)}'})
    finally:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass
