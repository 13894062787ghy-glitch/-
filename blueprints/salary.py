"""
工资管理蓝图
"""
import csv
from datetime import datetime
from io import StringIO
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
import models as db_model
import cache
from cache import cache_get, cache_set, cache_delete, cache_delete_pattern
from blueprints._common import (
    login_required, admin_required,
    get_form, get_float, get_int,
    get_pagination, make_pagination
)

salary_bp = Blueprint('salary', __name__, url_prefix='/salary')


def _invalidate_dashboard_cache(username=None):
    cache_delete('dashboard:admin')
    if username:
        cache_delete(f'dashboard:employee:{username}')
    else:
        cache_delete_pattern('dashboard:employee:*')


@salary_bp.route('/')
@login_required
def salary_list():
    from blueprints._common import current_user
    user = current_user()
    keyword = request.args.get('q', '').strip()
    page, per_page, offset = get_pagination(request.args.get('page', 1), 20)

    conn = db_model.get_conn()

    base_query = "FROM salary_info WHERE 1=1"
    params = []

    if user['user_type'] != 'admin':
        base_query += " AND personal_salary_no LIKE ?"
        params.append('%' + user['username'] + '%')

    if keyword:
        base_query += " AND (employee_name LIKE ? OR employee_no LIKE ?)"
        params.extend(['%' + keyword + '%', '%' + keyword + '%'])

    total = conn.execute("SELECT COUNT(*) " + base_query, params).fetchone()[0]
    items = conn.execute(
        "SELECT * " + base_query + " ORDER BY salary_year DESC, salary_month DESC LIMIT ? OFFSET ?",
        params + [per_page, offset]).fetchall()
    conn.close()

    pagination = make_pagination(total, page, per_page, 'salary.salary_list', q=keyword)
    return render_template('salary/list.html', items=items, keyword=keyword, pagination=pagination)


@salary_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_add():
    if request.method == 'POST':
        total = sum([get_float(f) for f in [
            'position_salary', 'seniority_salary', 'fixed_total', 'performance_salary',
            'overtime_salary', 'supplement_deduct', 'one_child_subsidy', 'housing_subsidy']])
        deduct = sum([get_float(f) for f in ['housing_fund', 'endowment_insurance',
                      'unemployment_insurance', 'medical_insurance', 'income_tax']])
        conn = db_model.get_conn()
        conn.execute('''INSERT INTO salary_info (
            personal_salary_no, department_no, department_name, employee_name,
            salary_year, salary_month, position_salary, seniority_salary, fixed_total,
            performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
            housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
            medical_insurance, income_tax, total_salary, net_salary)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            get_form('personal_salary_no'), get_form('department_no'), get_form('department_name'),
            get_form('employee_name', '-'), get_int('salary_year'), get_int('salary_month'),
            get_float('position_salary'), get_float('seniority_salary'), get_float('fixed_total'),
            get_float('performance_salary'), get_float('overtime_salary'), get_float('supplement_deduct'),
            get_float('one_child_subsidy'), get_float('housing_subsidy'),
            get_float('housing_fund'), get_float('endowment_insurance'),
            get_float('unemployment_insurance'), get_float('medical_insurance'),
            get_float('income_tax'), total, total - deduct))
        conn.commit()
        conn.close()
        _invalidate_dashboard_cache()
        flash('工资记录已添加。', 'success')
        return redirect(url_for('salary.salary_list'))
    return render_template('salary/form.html', item=None, title='新增工资记录', action='add')


@salary_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_edit(id):
    conn = db_model.get_conn()
    item = conn.execute('SELECT * FROM salary_info WHERE id=?', (id,)).fetchone()
    conn.close()
    if not item:
        flash('记录不存在', 'danger')
        return redirect(url_for('salary.salary_list'))
    if request.method == 'POST':
        total = sum([get_float(f) for f in [
            'position_salary', 'seniority_salary', 'fixed_total', 'performance_salary',
            'overtime_salary', 'supplement_deduct', 'one_child_subsidy', 'housing_subsidy']])
        deduct = sum([get_float(f) for f in ['housing_fund', 'endowment_insurance',
                      'unemployment_insurance', 'medical_insurance', 'income_tax']])
        conn = db_model.get_conn()
        conn.execute('''UPDATE salary_info SET
            personal_salary_no=?, department_no=?, department_name=?, employee_name=?,
            salary_year=?, salary_month=?, position_salary=?, seniority_salary=?, fixed_total=?,
            performance_salary=?, overtime_salary=?, supplement_deduct=?, one_child_subsidy=?,
            housing_subsidy=?, housing_fund=?, endowment_insurance=?, unemployment_insurance=?,
            medical_insurance=?, income_tax=?, total_salary=?, net_salary=? WHERE id=?''', (
            get_form('personal_salary_no'), get_form('department_no'), get_form('department_name'),
            get_form('employee_name'), get_int('salary_year'), get_int('salary_month'),
            get_float('position_salary'), get_float('seniority_salary'), get_float('fixed_total'),
            get_float('performance_salary'), get_float('overtime_salary'), get_float('supplement_deduct'),
            get_float('one_child_subsidy'), get_float('housing_subsidy'),
            get_float('housing_fund'), get_float('endowment_insurance'),
            get_float('unemployment_insurance'), get_float('medical_insurance'),
            get_float('income_tax'), total, total - deduct, id))
        conn.commit()
        conn.close()
        _invalidate_dashboard_cache()
        flash('已更新。', 'success')
        return redirect(url_for('salary.salary_list'))
    return render_template('salary/form.html', item=item, title='编辑工资记录', action='edit')


@salary_bp.route('/<int:id>/delete')
@login_required
@admin_required
def salary_delete(id):
    conn = db_model.get_conn()
    conn.execute('DELETE FROM salary_info WHERE id=?', (id,))
    conn.commit()
    conn.close()
    _invalidate_dashboard_cache()
    flash('已删除。', 'info')
    return redirect(url_for('salary.salary_list'))


@salary_bp.route('/export')
@login_required
@admin_required
def salary_export():
    conn = db_model.get_conn()
    items = conn.execute('SELECT * FROM salary_info ORDER BY salary_year DESC, salary_month DESC').fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'ID', '个人工资号', '员工姓名', '部门编号', '部门名称',
        '年份', '月份', '岗位工资', '年功工资', '固定合计',
        '效益工资', '加班工资', '补扣工资', '独生保健补贴', '房屋补贴',
        '公积金', '养老保险', '失业保险', '医疗保险', '所得税',
        '总工资', '实发工资'
    ])

    for item in items:
        writer.writerow([
            item['id'], item['personal_salary_no'], item['employee_name'],
            item['department_no'], item['department_name'],
            item['salary_year'], item['salary_month'],
            item['position_salary'], item['seniority_salary'], item['fixed_total'],
            item['performance_salary'], item['overtime_salary'], item['supplement_deduct'],
            item['one_child_subsidy'], item['housing_subsidy'],
            item['housing_fund'], item['endowment_insurance'], item['unemployment_insurance'],
            item['medical_insurance'], item['income_tax'],
            item['total_salary'], item['net_salary']
        ])

    output.seek(0)
    return Response(
        output,
        mimetype='text/csv; charset=utf-8',
        headers={'Content-Disposition': f'attachment; filename=工资数据_{datetime.now().strftime("%Y%m%d")}.csv'}
    )


@salary_bp.route('/export_excel')
@login_required
@admin_required
def salary_export_excel():
    conn = db_model.get_conn()
    try:
        items = conn.execute('SELECT * FROM salary_info ORDER BY salary_year DESC, salary_month DESC').fetchall()
        salary_list_data = [dict(item) for item in items]
    finally:
        conn.close()

    from export import export_salary_excel
    _invalidate_dashboard_cache()
    return export_salary_excel(salary_list_data)


@salary_bp.route('/import', methods=['GET', 'POST'])
@login_required
@admin_required
def salary_import():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('请选择要导入的CSV文件', 'error')
            return redirect(url_for('salary.salary_import'))

        file = request.files['file']
        if file.filename == '':
            flash('请选择文件', 'error')
            return redirect(url_for('salary.salary_import'))

        if file and file.filename.endswith('.csv'):
            try:
                content = file.read().decode('utf-8-sig')
                reader = csv.reader(content.splitlines())
                header = next(reader)

                conn = db_model.get_conn()
                imported = 0
                errors = []

                for i, row in enumerate(reader, start=2):
                    if len(row) < 7:
                        errors.append(f'第{i}行数据不完整')
                        continue

                    try:
                        personal_salary_no = row[1].strip() if len(row) > 1 else ''
                        employee_name = row[2].strip() if len(row) > 2 else ''
                        department_no = row[3].strip() if len(row) > 3 else 'D001'
                        department_name = row[4].strip() if len(row) > 4 else ''
                        salary_year = int(row[5].strip()) if len(row) > 5 and row[5].strip() else 2024
                        salary_month = int(row[6].strip()) if len(row) > 6 and row[6].strip() else 1
                        position_salary = float(row[7].strip()) if len(row) > 7 and row[7].strip() else 0
                        seniority_salary = float(row[8].strip()) if len(row) > 8 and row[8].strip() else 0
                        fixed_total = float(row[9].strip()) if len(row) > 9 and row[9].strip() else 0
                        performance_salary = float(row[10].strip()) if len(row) > 10 and row[10].strip() else 0
                        overtime_salary = float(row[11].strip()) if len(row) > 11 and row[11].strip() else 0
                        supplement_deduct = float(row[12].strip()) if len(row) > 12 and row[12].strip() else 0
                        one_child_subsidy = float(row[13].strip()) if len(row) > 13 and row[13].strip() else 0
                        housing_subsidy = float(row[14].strip()) if len(row) > 14 and row[14].strip() else 0
                        housing_fund = float(row[15].strip()) if len(row) > 15 and row[15].strip() else 0
                        endowment_insurance = float(row[16].strip()) if len(row) > 16 and row[16].strip() else 0
                        unemployment_insurance = float(row[17].strip()) if len(row) > 17 and row[17].strip() else 0
                        medical_insurance = float(row[18].strip()) if len(row) > 18 and row[18].strip() else 0
                        income_tax = float(row[19].strip()) if len(row) > 19 and row[19].strip() else 0
                        total_salary = float(row[20].strip()) if len(row) > 20 and row[20].strip() else 0
                        net_salary = float(row[21].strip()) if len(row) > 21 and row[21].strip() else 0

                        if not personal_salary_no or not employee_name:
                            errors.append(f'第{i}行缺少必填字段')
                            continue

                        exists = conn.execute(
                            'SELECT id FROM salary_info WHERE personal_salary_no=? AND salary_year=? AND salary_month=?',
                            (personal_salary_no, salary_year, salary_month)).fetchone()
                        if exists:
                            conn.execute('''UPDATE salary_info SET employee_name=?, department_no=?, department_name=?,
                                position_salary=?, seniority_salary=?, fixed_total=?, performance_salary=?,
                                overtime_salary=?, supplement_deduct=?, one_child_subsidy=?, housing_subsidy=?,
                                housing_fund=?, endowment_insurance=?, unemployment_insurance=?,
                                medical_insurance=?, income_tax=?, total_salary=?, net_salary=?
                                WHERE personal_salary_no=? AND salary_year=? AND salary_month=?''', (
                                employee_name, department_no, department_name,
                                position_salary, seniority_salary, fixed_total, performance_salary,
                                overtime_salary, supplement_deduct, one_child_subsidy, housing_subsidy,
                                housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary,
                                personal_salary_no, salary_year, salary_month))
                        else:
                            conn.execute('''INSERT INTO salary_info (
                                personal_salary_no, department_no, department_name, employee_name,
                                salary_year, salary_month, position_salary, seniority_salary, fixed_total,
                                performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                                housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary)
                                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
                                personal_salary_no, department_no, department_name, employee_name,
                                salary_year, salary_month, position_salary, seniority_salary, fixed_total,
                                performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
                                housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
                                medical_insurance, income_tax, total_salary, net_salary))
                        imported += 1
                    except Exception as e:
                        errors.append(f'第{i}行导入失败: {str(e)}')

                conn.commit()
                conn.close()
                _invalidate_dashboard_cache()

                flash(f'导入完成！成功导入 {imported} 条记录', 'success')
                if errors:
                    flash(f'有 {len(errors)} 条记录导入失败', 'warning')

            except Exception as e:
                flash(f'文件解析失败: {str(e)}', 'error')

        return redirect(url_for('salary.salary_list'))

    return render_template('salary/import.html')
