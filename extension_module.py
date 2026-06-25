"""
智臻管理平台 - 扩展功能模块
包含：审批中心、部门管理、角色权限、工作日志、会议管理、项目管理、
消息通知、文档中心、意见反馈、奖惩管理、调岗调薪、离职管理、
入职管理、投票问卷、积分商城、签到打卡
"""

import random
from datetime import datetime, timedelta
from flask import render_template, request, redirect, url_for, flash, session
from functools import wraps
import models as db_model


def init_extension_routes(app, login_required, admin_required, current_user, get_form):
    """初始化扩展功能路由"""

    # ================ 1. 审批中心 ================

    @app.route('/approvals')
    @login_required
    def approval_list():
        user = current_user()
        keyword = request.args.get('q', '').strip()
        status = request.args.get('status', 'all')
        
        conn = db_model.get_conn()
        
        if user['user_type'] == 'admin':
            base_query = "FROM approvals WHERE 1=1"
            params = []
        else:
            base_query = "FROM approvals WHERE applicant_no=?"
            params = [user['username']]
        
        if keyword:
            base_query += " AND (title LIKE ? OR applicant_name LIKE ?)"
            params.extend(['%' + keyword + '%', '%' + keyword + '%'])
        
        if status != 'all':
            base_query += " AND status=?"
            params.append(status)
        
        items = conn.execute(f"SELECT * {base_query} ORDER BY created_at DESC LIMIT 100", params).fetchall()
        
        pending_count = conn.execute("SELECT COUNT(*) FROM approvals WHERE status='待审批'").fetchone()[0]
        
        conn.close()
        return render_template('approval/list.html', items=items, keyword=keyword, 
                             status=status, pending_count=pending_count)

    @app.route('/approvals/<int:id>')
    @login_required
    def approval_detail(id):
        user = current_user()
        conn = db_model.get_conn()
        item = conn.execute('SELECT * FROM approvals WHERE id=?', (id,)).fetchone()
        conn.close()
        
        if not item:
            flash('审批单不存在', 'danger')
            return redirect(url_for('approval_list'))
        
        return render_template('approval/detail.html', item=item)

    @app.route('/approvals/<int:id>/approve', methods=['POST'])
    @login_required
    @admin_required
    def approval_approve(id):
        conn = db_model.get_conn()
        item = conn.execute('SELECT * FROM approvals WHERE id=?', (id,)).fetchone()
        
        if item and item['status'] == '待审批':
            remark = request.form.get('remark', '')
            conn.execute("UPDATE approvals SET status='已通过', current_approver=?, updated_at=? WHERE id=?",
                        ('admin', datetime.now().strftime('%Y-%m-%d %H:%M:%S'), id))
            conn.commit()
            flash('已通过审批', 'success')
        else:
            flash('审批状态不正确', 'danger')
        
        conn.close()
        return redirect(url_for('approval_detail', id=id))

    @app.route('/approvals/<int:id>/reject', methods=['POST'])
    @login_required
    @admin_required
    def approval_reject(id):
        conn = db_model.get_conn()
        item = conn.execute('SELECT * FROM approvals WHERE id=?', (id,)).fetchone()
        
        if item and item['status'] == '待审批':
            remark = request.form.get('remark', '')
            conn.execute("UPDATE approvals SET status='已拒绝', current_approver=?, updated_at=? WHERE id=?",
                        ('admin', datetime.now().strftime('%Y-%m-%d %H:%M:%S'), id))
            conn.commit()
            flash('已拒绝审批', 'warning')
        else:
            flash('审批状态不正确', 'danger')
        
        conn.close()
        return redirect(url_for('approval_detail', id=id))

    # ================ 2. 部门管理 ================

    @app.route('/departments')
    @login_required
    @admin_required
    def department_list():
        keyword = request.args.get('q', '').strip()
        conn = db_model.get_conn()
        
        if keyword:
            items = conn.execute("SELECT * FROM departments WHERE dept_name LIKE ? ORDER BY sort_order, id",
                               ('%' + keyword + '%',)).fetchall()
        else:
            items = conn.execute('SELECT * FROM departments ORDER BY sort_order, id').fetchall()
        
        conn.close()
        return render_template('department/list.html', items=items, keyword=keyword)

    @app.route('/departments/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def department_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            dept_no = 'DEPT' + str(conn.execute('SELECT COUNT(*) FROM departments').fetchone()[0] + 1).zfill(3)
            conn.execute('''INSERT INTO departments 
                (dept_no, dept_name, parent_id, dept_head, phone, description, sort_order)
                VALUES (?,?,?,?,?,?,?)''',
                (dept_no, get_form('dept_name'), int(get_form('parent_id', '0')),
                 get_form('dept_head'), get_form('phone'), get_form('description'),
                 int(get_form('sort_order', '0'))))
            conn.commit()
            conn.close()
            flash('部门添加成功', 'success')
            return redirect(url_for('department_list'))
        
        conn = db_model.get_conn()
        depts = conn.execute('SELECT * FROM departments ORDER BY sort_order').fetchall()
        conn.close()
        return render_template('department/form.html', item=None, depts=depts)

    @app.route('/departments/<int:id>/edit', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def department_edit(id):
        conn = db_model.get_conn()
        
        if request.method == 'POST':
            conn.execute('''UPDATE departments SET 
                dept_name=?, parent_id=?, dept_head=?, phone=?, description=?, sort_order=?, status=?
                WHERE id=?''',
                (get_form('dept_name'), int(get_form('parent_id', '0')),
                 get_form('dept_head'), get_form('phone'), get_form('description'),
                 int(get_form('sort_order', '0')), get_form('status'), id))
            conn.commit()
            conn.close()
            flash('部门更新成功', 'success')
            return redirect(url_for('department_list'))
        
        item = conn.execute('SELECT * FROM departments WHERE id=?', (id,)).fetchone()
        depts = conn.execute('SELECT * FROM departments WHERE id!=? ORDER BY sort_order', (id,)).fetchall()
        conn.close()
        return render_template('department/form.html', item=item, depts=depts)

    @app.route('/departments/<int:id>/delete')
    @login_required
    @admin_required
    def department_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM departments WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('部门已删除', 'success')
        return redirect(url_for('department_list'))

    # ================ 3. 角色管理 ================

    @app.route('/roles')
    @login_required
    @admin_required
    def role_list():
        conn = db_model.get_conn()
        items = conn.execute('SELECT * FROM roles ORDER BY id').fetchall()
        conn.close()
        return render_template('role/list.html', items=items)

    @app.route('/roles/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def role_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            conn.execute('''INSERT INTO roles (role_name, role_code, description, permissions, status)
                VALUES (?,?,?,?,?)''',
                (get_form('role_name'), get_form('role_code'), get_form('description'),
                 get_form('permissions'), get_form('status', '启用')))
            conn.commit()
            conn.close()
            flash('角色添加成功', 'success')
            return redirect(url_for('role_list'))
        return render_template('role/form.html', item=None)

    @app.route('/roles/<int:id>/edit', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def role_edit(id):
        conn = db_model.get_conn()
        
        if request.method == 'POST':
            conn.execute('''UPDATE roles SET role_name=?, role_code=?, description=?, 
                permissions=?, status=? WHERE id=?''',
                (get_form('role_name'), get_form('role_code'), get_form('description'),
                 get_form('permissions'), get_form('status'), id))
            conn.commit()
            conn.close()
            flash('角色更新成功', 'success')
            return redirect(url_for('role_list'))
        
        item = conn.execute('SELECT * FROM roles WHERE id=?', (id,)).fetchone()
        conn.close()
        return render_template('role/form.html', item=item)

    @app.route('/roles/<int:id>/delete')
    @login_required
    @admin_required
    def role_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM roles WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('角色已删除', 'success')
        return redirect(url_for('role_list'))

    # ================ 4. 工作日志 ================

    @app.route('/worklogs')
    @login_required
    @admin_required
    def worklog_list():
        keyword = request.args.get('q', '').strip()
        log_type = request.args.get('type', 'all')
        conn = db_model.get_conn()
        
        base_query = "FROM work_logs WHERE 1=1"
        params = []
        
        if keyword:
            base_query += " AND (employee_name LIKE ? OR content LIKE ?)"
            params.extend(['%' + keyword + '%', '%' + keyword + '%'])
        
        if log_type != 'all':
            base_query += " AND log_type=?"
            params.append(log_type)
        
        items = conn.execute(f"SELECT * {base_query} ORDER BY created_at DESC LIMIT 100", params).fetchall()
        conn.close()
        return render_template('worklog/list.html', items=items, keyword=keyword, log_type=log_type)

    @app.route('/employee/worklogs')
    @login_required
    def employee_worklogs():
        user = current_user()
        conn = db_model.get_conn()
        items = conn.execute("SELECT * FROM work_logs WHERE employee_no=? ORDER BY created_at DESC LIMIT 50",
                           (user['username'],)).fetchall()
        conn.close()
        return render_template('employee/worklog_list.html', items=items)

    @app.route('/employee/worklogs/add', methods=['GET', 'POST'])
    @login_required
    def employee_worklog_add():
        user = current_user()
        
        if request.method == 'POST':
            conn = db_model.get_conn()
            emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
            
            log_type = get_form('log_type', '日报')
            conn.execute('''INSERT INTO work_logs 
                (log_type, employee_no, employee_name, department, log_date, content, plan, problem, remark)
                VALUES (?,?,?,?,?,?,?,?,?)''',
                (log_type, user['username'], emp['employee_name'] if emp else '',
                 emp['department'] if emp else '', get_form('log_date'),
                 get_form('content'), get_form('plan'), get_form('problem'), get_form('remark')))
            conn.commit()
            conn.close()
            flash('日志提交成功', 'success')
            return redirect(url_for('employee_worklogs'))
        
        return render_template('employee/worklog_form.html')

    # ================ 5. 会议管理 ================

    @app.route('/meetings')
    @login_required
    @admin_required
    def meeting_list():
        keyword = request.args.get('q', '').strip()
        conn = db_model.get_conn()
        
        if keyword:
            items = conn.execute("SELECT * FROM meetings WHERE title LIKE ? OR room LIKE ? ORDER BY meeting_date DESC",
                               ('%' + keyword + '%', '%' + keyword + '%')).fetchall()
        else:
            items = conn.execute('SELECT * FROM meetings ORDER BY meeting_date DESC LIMIT 50').fetchall()
        
        conn.close()
        return render_template('meeting/list.html', items=items, keyword=keyword)

    @app.route('/meetings/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def meeting_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            meeting_no = 'MTG' + str(conn.execute('SELECT COUNT(*) FROM meetings').fetchone()[0] + 1).zfill(4)
            conn.execute('''INSERT INTO meetings 
                (meeting_no, title, room, meeting_date, start_time, end_time, organizer, participants, content, status)
                VALUES (?,?,?,?,?,?,?,?,?,?)''',
                (meeting_no, get_form('title'), get_form('room'), get_form('meeting_date'),
                 get_form('start_time'), get_form('end_time'), get_form('organizer'),
                 get_form('participants'), get_form('content'), '未开始'))
            conn.commit()
            conn.close()
            flash('会议添加成功', 'success')
            return redirect(url_for('meeting_list'))
        return render_template('meeting/form.html', item=None)

    @app.route('/meetings/<int:id>/edit', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def meeting_edit(id):
        conn = db_model.get_conn()
        
        if request.method == 'POST':
            conn.execute('''UPDATE meetings SET 
                title=?, room=?, meeting_date=?, start_time=?, end_time=?, 
                organizer=?, participants=?, content=?, minutes=?, status=?
                WHERE id=?''',
                (get_form('title'), get_form('room'), get_form('meeting_date'),
                 get_form('start_time'), get_form('end_time'), get_form('organizer'),
                 get_form('participants'), get_form('content'), get_form('minutes'),
                 get_form('status'), id))
            conn.commit()
            conn.close()
            flash('会议更新成功', 'success')
            return redirect(url_for('meeting_list'))
        
        item = conn.execute('SELECT * FROM meetings WHERE id=?', (id,)).fetchone()
        conn.close()
        return render_template('meeting/form.html', item=item)

    @app.route('/meetings/<int:id>/delete')
    @login_required
    @admin_required
    def meeting_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM meetings WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('会议已删除', 'success')
        return redirect(url_for('meeting_list'))

    # ================ 6. 项目管理 ================

    @app.route('/projects')
    @login_required
    @admin_required
    def project_list():
        keyword = request.args.get('q', '').strip()
        status = request.args.get('status', 'all')
        conn = db_model.get_conn()
        
        base_query = "FROM projects WHERE 1=1"
        params = []
        
        if keyword:
            base_query += " AND (project_name LIKE ? OR manager LIKE ?)"
            params.extend(['%' + keyword + '%', '%' + keyword + '%'])
        
        if status != 'all':
            base_query += " AND status=?"
            params.append(status)
        
        items = conn.execute(f"SELECT * {base_query} ORDER BY created_at DESC", params).fetchall()
        conn.close()
        return render_template('project/list.html', items=items, keyword=keyword, status=status)

    @app.route('/projects/<int:id>')
    @login_required
    @admin_required
    def project_detail(id):
        conn = db_model.get_conn()
        project = conn.execute('SELECT * FROM projects WHERE id=?', (id,)).fetchone()
        tasks = conn.execute('SELECT * FROM project_tasks WHERE project_id=? ORDER BY id', (id,)).fetchall()
        conn.close()
        return render_template('project/detail.html', project=project, tasks=tasks)

    @app.route('/projects/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def project_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            project_no = 'PRJ' + str(conn.execute('SELECT COUNT(*) FROM projects').fetchone()[0] + 1).zfill(4)
            conn.execute('''INSERT INTO projects 
                (project_no, project_name, project_type, manager, members, start_date, end_date, budget, description, status)
                VALUES (?,?,?,?,?,?,?,?,?,?)''',
                (project_no, get_form('project_name'), get_form('project_type'),
                 get_form('manager'), get_form('members'), get_form('start_date'),
                 get_form('end_date'), float(get_form('budget', '0')),
                 get_form('description'), '进行中'))
            conn.commit()
            conn.close()
            flash('项目添加成功', 'success')
            return redirect(url_for('project_list'))
        return render_template('project/form.html', item=None)

    @app.route('/projects/<int:id>/tasks/add', methods=['POST'])
    @login_required
    @admin_required
    def project_task_add(id):
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO project_tasks 
            (project_id, task_name, assignee, priority, start_date, due_date, description, status)
            VALUES (?,?,?,?,?,?,?,?)''',
            (id, get_form('task_name'), get_form('assignee'),
             get_form('priority', '中'), get_form('start_date'),
             get_form('due_date'), get_form('description'), '待开始'))
        conn.commit()
        conn.close()
        flash('任务添加成功', 'success')
        return redirect(url_for('project_detail', id=id))

    @app.route('/projects/<int:id>/delete')
    @login_required
    @admin_required
    def project_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM projects WHERE id=?', (id,))
        conn.execute('DELETE FROM project_tasks WHERE project_id=?', (id,))
        conn.commit()
        conn.close()
        flash('项目已删除', 'success')
        return redirect(url_for('project_list'))

    # ================ 7. 消息通知 ================

    @app.route('/notifications')
    @login_required
    def notification_list():
        user = current_user()
        conn = db_model.get_conn()
        items = conn.execute("SELECT * FROM notifications WHERE receiver_no=? ORDER BY created_at DESC LIMIT 50",
                           (user['username'],)).fetchall()
        unread_count = conn.execute("SELECT COUNT(*) FROM notifications WHERE receiver_no=? AND is_read=0",
                                  (user['username'],)).fetchone()[0]
        conn.close()
        return render_template('notification/list.html', items=items, unread_count=unread_count)

    @app.route('/notifications/<int:id>/read')
    @login_required
    def notification_read(id):
        user = current_user()
        conn = db_model.get_conn()
        conn.execute("UPDATE notifications SET is_read=1 WHERE id=? AND receiver_no=?",
                    (id, user['username']))
        conn.commit()
        conn.close()
        return redirect(url_for('notification_list'))

    # ================ 8. 文档中心 ================

    @app.route('/documents')
    @login_required
    @admin_required
    def document_list():
        keyword = request.args.get('q', '').strip()
        category = request.args.get('category', 'all')
        conn = db_model.get_conn()
        
        base_query = "FROM documents WHERE 1=1"
        params = []
        
        if keyword:
            base_query += " AND (title LIKE ? OR author LIKE ?)"
            params.extend(['%' + keyword + '%', '%' + keyword + '%'])
        
        if category != 'all':
            base_query += " AND category=?"
            params.append(category)
        
        items = conn.execute(f"SELECT * {base_query} ORDER BY created_at DESC", params).fetchall()
        conn.close()
        return render_template('document/list.html', items=items, keyword=keyword, category=category)

    @app.route('/documents/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def document_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            doc_no = 'DOC' + str(conn.execute('SELECT COUNT(*) FROM documents').fetchone()[0] + 1).zfill(5)
            conn.execute('''INSERT INTO documents 
                (doc_no, title, category, author, description, permission)
                VALUES (?,?,?,?,?,?)''',
                (doc_no, get_form('title'), get_form('category'),
                 get_form('author'), get_form('description'),
                 get_form('permission', '全员可见')))
            conn.commit()
            conn.close()
            flash('文档添加成功', 'success')
            return redirect(url_for('document_list'))
        return render_template('document/form.html', item=None)

    @app.route('/documents/<int:id>/delete')
    @login_required
    @admin_required
    def document_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM documents WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('文档已删除', 'success')
        return redirect(url_for('document_list'))

    # ================ 9. 意见反馈 ================

    @app.route('/feedbacks')
    @login_required
    @admin_required
    def feedback_list():
        status = request.args.get('status', 'all')
        conn = db_model.get_conn()
        
        if status == 'all':
            items = conn.execute('SELECT * FROM feedbacks ORDER BY created_at DESC LIMIT 100').fetchall()
        else:
            items = conn.execute('SELECT * FROM feedbacks WHERE status=? ORDER BY created_at DESC',
                               (status,)).fetchall()
        
        conn.close()
        return render_template('feedback/list.html', items=items, status=status)

    @app.route('/feedbacks/<int:id>/reply', methods=['POST'])
    @login_required
    @admin_required
    def feedback_reply(id):
        reply = get_form('reply')
        conn = db_model.get_conn()
        conn.execute("UPDATE feedbacks SET reply=?, status='已处理', reply_at=? WHERE id=?",
                    (reply, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), id))
        conn.commit()
        conn.close()
        flash('回复成功', 'success')
        return redirect(url_for('feedback_list'))

    @app.route('/employee/feedback')
    @login_required
    def employee_feedback():
        user = current_user()
        conn = db_model.get_conn()
        items = conn.execute("SELECT * FROM feedbacks WHERE employee_no=? ORDER BY created_at DESC",
                           (user['username'],)).fetchall()
        conn.close()
        return render_template('employee/feedback_list.html', items=items)

    @app.route('/employee/feedback/add', methods=['GET', 'POST'])
    @login_required
    def employee_feedback_add():
        user = current_user()
        
        if request.method == 'POST':
            conn = db_model.get_conn()
            emp = conn.execute('SELECT * FROM employees WHERE employee_no=?', (user['username'],)).fetchone()
            is_anon = 1 if request.form.get('is_anonymous') else 0
            fb_no = 'FB' + str(conn.execute('SELECT COUNT(*) FROM feedbacks').fetchone()[0] + 1).zfill(5)
            
            conn.execute('''INSERT INTO feedbacks 
                (feedback_no, employee_no, employee_name, type, title, content, is_anonymous)
                VALUES (?,?,?,?,?,?,?)''',
                (fb_no, user['username'], emp['employee_name'] if emp and not is_anon else '',
                 get_form('type'), get_form('title'), get_form('content'), is_anon))
            conn.commit()
            conn.close()
            flash('反馈提交成功', 'success')
            return redirect(url_for('employee_feedback'))
        
        return render_template('employee/feedback_form.html')

    # ================ 10. 奖惩管理 ================

    @app.route('/rewards-punishments')
    @login_required
    @admin_required
    def rp_list():
        keyword = request.args.get('q', '').strip()
        rp_type = request.args.get('type', 'all')
        conn = db_model.get_conn()
        
        base_query = "FROM rewards_punishments WHERE 1=1"
        params = []
        
        if keyword:
            base_query += " AND (employee_name LIKE ? OR reason LIKE ?)"
            params.extend(['%' + keyword + '%', '%' + keyword + '%'])
        
        if rp_type != 'all':
            base_query += " AND type=?"
            params.append(rp_type)
        
        items = conn.execute(f"SELECT * {base_query} ORDER BY created_at DESC LIMIT 100", params).fetchall()
        conn.close()
        return render_template('rp/list.html', items=items, keyword=keyword, rp_type=rp_type)

    @app.route('/rewards-punishments/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def rp_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            rp_no = 'RP' + str(conn.execute('SELECT COUNT(*) FROM rewards_punishments').fetchone()[0] + 1).zfill(5)
            conn.execute('''INSERT INTO rewards_punishments 
                (rp_no, employee_no, employee_name, department, type, category, amount, reason, rp_date, approver, remark)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                (rp_no, get_form('employee_no'), get_form('employee_name'),
                 get_form('department'), get_form('type'), get_form('category'),
                 float(get_form('amount', '0')), get_form('reason'),
                 get_form('rp_date'), get_form('approver'), get_form('remark')))
            conn.commit()
            conn.close()
            flash('奖惩记录添加成功', 'success')
            return redirect(url_for('rp_list'))
        return render_template('rp/form.html', item=None)

    @app.route('/rewards-punishments/<int:id>/delete')
    @login_required
    @admin_required
    def rp_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM rewards_punishments WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('奖惩记录已删除', 'success')
        return redirect(url_for('rp_list'))

    # ================ 11. 调岗调薪 ================

    @app.route('/position-changes')
    @login_required
    @admin_required
    def position_change_list():
        keyword = request.args.get('q', '').strip()
        conn = db_model.get_conn()
        
        if keyword:
            items = conn.execute("SELECT * FROM position_changes WHERE employee_name LIKE ? ORDER BY created_at DESC",
                               ('%' + keyword + '%',)).fetchall()
        else:
            items = conn.execute('SELECT * FROM position_changes ORDER BY created_at DESC LIMIT 50').fetchall()
        
        conn.close()
        return render_template('position_change/list.html', items=items, keyword=keyword)

    @app.route('/position-changes/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def position_change_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            change_no = 'PC' + str(conn.execute('SELECT COUNT(*) FROM position_changes').fetchone()[0] + 1).zfill(5)
            conn.execute('''INSERT INTO position_changes 
                (change_no, employee_no, employee_name, change_type, old_dept, old_position, old_salary,
                 new_dept, new_position, new_salary, effective_date, reason, approver, status, remark)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                (change_no, get_form('employee_no'), get_form('employee_name'),
                 get_form('change_type'), get_form('old_dept'), get_form('old_position'),
                 float(get_form('old_salary', '0')), get_form('new_dept'), get_form('new_position'),
                 float(get_form('new_salary', '0')), get_form('effective_date'),
                 get_form('reason'), get_form('approver'), '已生效', get_form('remark')))
            conn.commit()
            conn.close()
            flash('调岗调薪记录添加成功', 'success')
            return redirect(url_for('position_change_list'))
        return render_template('position_change/form.html', item=None)

    @app.route('/position-changes/<int:id>/delete')
    @login_required
    @admin_required
    def position_change_delete(id):
        conn = db_model.get_conn()
        conn.execute('DELETE FROM position_changes WHERE id=?', (id,))
        conn.commit()
        conn.close()
        flash('记录已删除', 'success')
        return redirect(url_for('position_change_list'))

    # ================ 12. 离职管理 ================

    @app.route('/resignations')
    @login_required
    @admin_required
    def resignation_list():
        status = request.args.get('status', 'all')
        conn = db_model.get_conn()
        
        if status == 'all':
            items = conn.execute('SELECT * FROM resignations ORDER BY created_at DESC').fetchall()
        else:
            items = conn.execute('SELECT * FROM resignations WHERE status=? ORDER BY created_at DESC',
                               (status,)).fetchall()
        
        conn.close()
        return render_template('resignation/list.html', items=items, status=status)

    @app.route('/resignations/<int:id>/approve', methods=['POST'])
    @login_required
    @admin_required
    def resignation_approve(id):
        conn = db_model.get_conn()
        conn.execute("UPDATE resignations SET status='已批准', approver='admin' WHERE id=? AND status='待审批'", (id,))
        conn.commit()
        conn.close()
        flash('已批准离职申请', 'success')
        return redirect(url_for('resignation_list'))

    # ================ 13. 入职管理 ================

    @app.route('/onboarding')
    @login_required
    @admin_required
    def onboarding_list():
        status = request.args.get('status', 'all')
        conn = db_model.get_conn()
        
        if status == 'all':
            items = conn.execute('SELECT * FROM onboarding ORDER BY created_at DESC').fetchall()
        else:
            items = conn.execute('SELECT * FROM onboarding WHERE status=? ORDER BY created_at DESC',
                               (status,)).fetchall()
        
        conn.close()
        return render_template('onboarding/list.html', items=items, status=status)

    @app.route('/onboarding/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def onboarding_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            ob_no = 'OB' + str(conn.execute('SELECT COUNT(*) FROM onboarding').fetchone()[0] + 1).zfill(5)
            conn.execute('''INSERT INTO onboarding 
                (onboarding_no, candidate_name, phone, email, position, department, status)
                VALUES (?,?,?,?,?,?,?)''',
                (ob_no, get_form('candidate_name'), get_form('phone'),
                 get_form('email'), get_form('position'),
                 get_form('department'), '待入职'))
            conn.commit()
            conn.close()
            flash('入职记录添加成功', 'success')
            return redirect(url_for('onboarding_list'))
        return render_template('onboarding/form.html', item=None)

    # ================ 14. 投票/问卷 ================

    @app.route('/surveys')
    @login_required
    @admin_required
    def survey_list():
        conn = db_model.get_conn()
        items = conn.execute('SELECT * FROM surveys ORDER BY created_at DESC').fetchall()
        conn.close()
        return render_template('survey/list.html', items=items)

    @app.route('/surveys/add', methods=['GET', 'POST'])
    @login_required
    @admin_required
    def survey_add():
        if request.method == 'POST':
            conn = db_model.get_conn()
            survey_no = 'SV' + str(conn.execute('SELECT COUNT(*) FROM surveys').fetchone()[0] + 1).zfill(5)
            conn.execute('''INSERT INTO surveys 
                (survey_no, title, type, description, options, end_date, is_anonymous, creator)
                VALUES (?,?,?,?,?,?,?,?)''',
                (survey_no, get_form('title'), get_form('type', '投票'),
                 get_form('description'), get_form('options'), get_form('end_date'),
                 1 if request.form.get('is_anonymous') else 0, 'admin'))
            conn.commit()
            conn.close()
            flash('投票/问卷创建成功', 'success')
            return redirect(url_for('survey_list'))
        return render_template('survey/form.html', item=None)

    @app.route('/employee/surveys')
    @login_required
    def employee_surveys():
        user = current_user()
        conn = db_model.get_conn()
        items = conn.execute("SELECT * FROM surveys WHERE status='进行中' ORDER BY created_at DESC").fetchall()
        conn.close()
        return render_template('employee/survey_list.html', items=items)

    # ================ 15. 积分商城 ================

    @app.route('/points-mall')
    @login_required
    @admin_required
    def points_mall_admin():
        conn = db_model.get_conn()
        items = conn.execute('SELECT * FROM points_mall ORDER BY id').fetchall()
        conn.close()
        return render_template('points_mall/admin_list.html', items=items)

    @app.route('/points-mall/add', methods=['POST'])
    @login_required
    @admin_required
    def points_mall_add():
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO points_mall (item_name, points, stock, description, status)
            VALUES (?,?,?,?,?)''',
            (get_form('item_name'), int(get_form('points', '0')),
             int(get_form('stock', '0')), get_form('description'), '上架'))
        conn.commit()
        conn.close()
        flash('商品添加成功', 'success')
        return redirect(url_for('points_mall_admin'))

    @app.route('/employee/points-mall')
    @login_required
    def employee_points_mall():
        user = current_user()
        conn = db_model.get_conn()
        items = conn.execute("SELECT * FROM points_mall WHERE status='上架' ORDER BY id").fetchall()
        my_points = conn.execute("SELECT * FROM employee_points WHERE employee_no=?",
                               (user['username'],)).fetchone()
        conn.close()
        return render_template('employee/points_mall.html', items=items, my_points=my_points)

    # ================ 16. 签到打卡 ================

    @app.route('/checkin')
    @login_required
    def checkin_page():
        user = current_user()
        today = datetime.now().strftime('%Y-%m-%d')
        conn = db_model.get_conn()
        today_checkin = conn.execute("SELECT * FROM checkins WHERE employee_no=? AND checkin_date=?",
                                   (user['username'], today)).fetchone()
        recent = conn.execute("SELECT * FROM checkins WHERE employee_no=? ORDER BY checkin_date DESC LIMIT 10",
                            (user['username'],)).fetchall()
        conn.close()
        return render_template('employee/checkin.html', today_checkin=today_checkin, recent=recent, today=today)

    @app.route('/checkin/do', methods=['POST'])
    @login_required
    def do_checkin():
        user = current_user()
        now = datetime.now()
        today = now.strftime('%Y-%m-%d')
        time_str = now.strftime('%H:%M:%S')
        
        conn = db_model.get_conn()
        existing = conn.execute("SELECT * FROM checkins WHERE employee_no=? AND checkin_date=?",
                               (user['username'], today)).fetchone()
        
        if not existing:
            conn.execute('''INSERT INTO checkins 
                (employee_no, checkin_date, checkin_time, location, status)
                VALUES (?,?,?,?,?)''',
                (user['username'], today, time_str, '公司', '正常'))
            conn.commit()
            flash('签到成功', 'success')
        elif not existing['checkout_time']:
            conn.execute("UPDATE checkins SET checkout_time=? WHERE id=?",
                        (time_str, existing['id']))
            conn.commit()
            flash('签退成功', 'success')
        else:
            flash('今日已完成签到签退', 'info')
        
        conn.close()
        return redirect(url_for('checkin_page'))

    print("✓ 扩展功能模块已加载")
