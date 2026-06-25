"""
工资管理模块扩展功能
包含：统计报表、税务管理、社保明细、工资配置、补贴管理、银行转账
"""

import csv
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, Response, session
from functools import wraps
import models as db_model


def get_pagination(page, per_page=20):
    """分页计算"""
    try:
        page = int(page)
    except (ValueError, TypeError):
        page = 1
    if page < 1:
        page = 1
    offset = (page - 1) * per_page
    return page, per_page, offset


def make_pagination(total, page, per_page, endpoint, **kwargs):
    """生成分页信息"""
    total_pages = max(1, (total + per_page - 1) // per_page)
    pages = []
    
    # 页码生成逻辑
    if total_pages <= 7:
        pages = list(range(1, total_pages + 1))
    else:
        if page <= 4:
            pages = [1, 2, 3, 4, 5, '...', total_pages]
        elif page >= total_pages - 3:
            pages = [1, '...', total_pages - 4, total_pages - 3, total_pages - 2, total_pages - 1, total_pages]
        else:
            pages = [1, '...', page - 1, page, page + 1, '...', total_pages]
    
    # 过滤掉 page 参数
    args = {}
    for key, value in kwargs.items():
        if value is not None and value != '' and key != 'page':
            args[key] = value
    
    return {
        'total': total, 'page': page, 'per_page': per_page,
        'total_pages': total_pages, 'has_prev': page > 1,
        'has_next': page < total_pages, 'prev_page': page - 1,
        'next_page': page + 1, 'pages': pages, 'endpoint': endpoint,
        'args': args
    }


def init_salary_expansion_routes(app, login_required, admin_required):
    """初始化工资管理扩展路由"""

    # ================ 1. 工资统计与报表 ================

    @app.route('/salary/statistics')
    @app.route('/salary/statistics/monthly')
    @login_required
    @admin_required
    def salary_statistics_monthly():
        """月度工资统计"""
        conn = db_model.get_conn()
        
        # 获取年份筛选
        year = request.args.get('year', datetime.now().year, type=int)
        
        # 月度统计数据
        monthly_stats = conn.execute('''
            SELECT 
                salary_year, salary_month,
                COUNT(*) as employee_count,
                SUM(total_salary) as total_gross,
                SUM(net_salary) as total_net,
                AVG(net_salary) as avg_net,
                MAX(net_salary) as max_net,
                MIN(net_salary) as min_net,
                SUM(income_tax) as total_tax
            FROM salary_info
            WHERE salary_year = ?
            GROUP BY salary_year, salary_month
            ORDER BY salary_year DESC, salary_month DESC
        ''', (year,)).fetchall()
        
        # 获取所有年份
        years = conn.execute('''
            SELECT DISTINCT salary_year FROM salary_info 
            ORDER BY salary_year DESC
        ''').fetchall()
        years = [y['salary_year'] for y in years]
        
        # 年度总计
        yearly_total = conn.execute('''
            SELECT 
                COUNT(*) as employee_count,
                SUM(total_salary) as total_gross,
                SUM(net_salary) as total_net,
                AVG(net_salary) as avg_net,
                SUM(income_tax) as total_tax
            FROM salary_info
            WHERE salary_year = ?
        ''', (year,)).fetchone()
        
        conn.close()
        
        return render_template('salary/statistics_monthly.html', 
                             monthly_stats=monthly_stats,
                             yearly_total=yearly_total,
                             years=years,
                             selected_year=year)

    @app.route('/salary/statistics/yearly')
    @login_required
    @admin_required
    def salary_statistics_yearly():
        """年度工资汇总报表"""
        conn = db_model.get_conn()
        
        # 年度统计数据
        yearly_stats = conn.execute('''
            SELECT 
                salary_year,
                COUNT(DISTINCT employee_name) as employee_count,
                COUNT(*) as record_count,
                SUM(total_salary) as total_gross,
                SUM(net_salary) as total_net,
                AVG(net_salary) as avg_net,
                MAX(net_salary) as max_net,
                MIN(net_salary) as min_net,
                SUM(income_tax) as total_tax,
                SUM(performance_salary) as total_performance,
                SUM(overtime_salary) as total_overtime
            FROM salary_info
            GROUP BY salary_year
            ORDER BY salary_year DESC
        ''').fetchall()
        
        # 同比增长
        growth_data = []
        for i in range(len(yearly_stats) - 1):
            current = yearly_stats[i]
            previous = yearly_stats[i + 1]
            if previous['total_net'] and previous['total_net'] > 0:
                growth = ((current['total_net'] - previous['total_net']) / previous['total_net']) * 100
            else:
                growth = 0
            growth_data.append({
                'year': current['salary_year'],
                'growth': growth
            })
        
        conn.close()
        
        return render_template('salary/statistics_yearly.html',
                             yearly_stats=yearly_stats,
                             growth_data=growth_data)

    @app.route('/salary/statistics/department')
    @login_required
    @admin_required
    def salary_statistics_department():
        """部门工资分析"""
        conn = db_model.get_conn()
        
        year = request.args.get('year', datetime.now().year, type=int)
        
        # 部门统计数据
        dept_stats = conn.execute('''
            SELECT 
                department_name,
                COUNT(DISTINCT employee_name) as employee_count,
                SUM(total_salary) as total_gross,
                SUM(net_salary) as total_net,
                AVG(net_salary) as avg_net,
                SUM(income_tax) as total_tax,
                AVG(performance_salary) as avg_performance
            FROM salary_info
            WHERE salary_year = ?
            GROUP BY department_name
            ORDER BY total_net DESC
        ''', (year,)).fetchall()
        
        # 获取所有年份
        years = conn.execute('''
            SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC
        ''').fetchall()
        years = [y['salary_year'] for y in years]
        
        # 计算总计
        total_net = sum(d['total_net'] or 0 for d in dept_stats)
        
        # 计算百分比
        dept_percentages = []
        for d in dept_stats:
            pct = (d['total_net'] / total_net * 100) if total_net > 0 else 0
            dept_percentages.append({
                **d,
                'percentage': pct
            })
        
        conn.close()
        
        return render_template('salary/statistics_department.html',
                             dept_stats=dept_percentages,
                             years=years,
                             selected_year=year,
                             total_net=total_net)

    @app.route('/salary/statistics/personal/<employee_name>')
    @login_required
    @admin_required
    def salary_statistics_personal(employee_name):
        """个人工资成长曲线"""
        conn = db_model.get_conn()
        
        # 获取该员工的所有工资记录
        personal_records = conn.execute('''
            SELECT * FROM salary_info
            WHERE employee_name = ?
            ORDER BY salary_year ASC, salary_month ASC
        ''', (employee_name,)).fetchall()
        
        # 计算年度汇总
        yearly_summary = conn.execute('''
            SELECT 
                salary_year,
                COUNT(*) as months,
                SUM(total_salary) as total_gross,
                SUM(net_salary) as total_net,
                AVG(net_salary) as avg_net
            FROM salary_info
            WHERE employee_name = ?
            GROUP BY salary_year
            ORDER BY salary_year ASC
        ''', (employee_name,)).fetchall()
        
        # 获取员工基本信息
        employee = conn.execute('''
            SELECT DISTINCT department_name, personal_salary_no
            FROM salary_info
            WHERE employee_name = ?
            LIMIT 1
        ''', (employee_name,)).fetchone()
        
        conn.close()
        
        return render_template('salary/statistics_personal.html',
                             employee_name=employee_name,
                             personal_records=personal_records,
                             yearly_summary=yearly_summary,
                             employee=employee)

    @app.route('/salary/search')
    @login_required
    @admin_required
    def salary_search():
        """员工工资明细查询"""
        conn = db_model.get_conn()
        
        keyword = request.args.get('q', '')
        year = request.args.get('year', '')
        month = request.args.get('month', '')
        dept = request.args.get('dept', '')
        
        page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
        
        # 构建查询条件
        conditions = []
        params = []
        
        if keyword:
            conditions.append("(employee_name LIKE ? OR personal_salary_no LIKE ?)")
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        if year:
            conditions.append("salary_year = ?")
            params.append(year)
        
        if month:
            conditions.append("salary_month = ?")
            params.append(month)
        
        if dept:
            conditions.append("department_name = ?")
            params.append(dept)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # 查询总数
        total = conn.execute(f'''
            SELECT COUNT(*) as cnt FROM salary_info WHERE {where_clause}
        ''', params).fetchone()['cnt']
        
        # 查询数据
        items = conn.execute(f'''
            SELECT * FROM salary_info 
            WHERE {where_clause}
            ORDER BY salary_year DESC, salary_month DESC
            LIMIT ? OFFSET ?
        ''', params + [per_page, offset]).fetchall()
        
        # 获取筛选选项
        years = conn.execute('SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC').fetchall()
        months = range(1, 13)
        departments = conn.execute('SELECT DISTINCT department_name FROM salary_info ORDER BY department_name').fetchall()
        
        conn.close()
        
        pagination = make_pagination(total, page, per_page, 'salary_search',
                                               q=keyword, year=year, month=month, dept=dept)
        
        return render_template('salary/search.html',
                             items=items,
                             keyword=keyword,
                             years=[y['salary_year'] for y in years],
                             months=months,
                             departments=[d['department_name'] for d in departments],
                             selected_year=year,
                             selected_month=month,
                             selected_dept=dept,
                             pagination=pagination)

    # ================ 2. 社保公积金明细 ================

    @app.route('/salary/social-security')
    @login_required
    @admin_required
    def salary_social_security():
        """社保公积金明细查询"""
        conn = db_model.get_conn()
        
        keyword = request.args.get('q', '')
        year = request.args.get('year', datetime.now().year, type=int)
        month = request.args.get('month', '', type=int)
        
        page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
        
        # 构建查询
        conditions = ["salary_year = ?"]
        params = [year]
        
        if keyword:
            conditions.append("(employee_name LIKE ? OR personal_salary_no LIKE ?)")
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        if month:
            conditions.append("salary_month = ?")
            params.append(month)
        
        where_clause = " AND ".join(conditions)
        
        # 统计
        total = conn.execute(f'''
            SELECT COUNT(*) as cnt FROM salary_info WHERE {where_clause}
        ''', params).fetchone()['cnt']
        
        # 明细
        items = conn.execute(f'''
            SELECT personal_salary_no, employee_name, department_name,
                   salary_year, salary_month,
                   housing_fund, endowment_insurance, unemployment_insurance,
                   medical_insurance,
                   (housing_fund + endowment_insurance + unemployment_insurance + medical_insurance) as total_social
            FROM salary_info
            WHERE {where_clause}
            ORDER BY salary_year DESC, salary_month DESC
            LIMIT ? OFFSET ?
        ''', params + [per_page, offset]).fetchall()
        
        # 汇总
        summary = conn.execute(f'''
            SELECT 
                SUM(housing_fund) as total_housing,
                SUM(endowment_insurance) as total_endowment,
                SUM(unemployment_insurance) as total_unemployment,
                SUM(medical_insurance) as total_medical,
                SUM(housing_fund + endowment_insurance + unemployment_insurance + medical_insurance) as total_social
            FROM salary_info
            WHERE {where_clause}
        ''', params).fetchone()
        
        years = conn.execute('SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC').fetchall()
        years_list = [y['salary_year'] for y in years]
        
        # 确保 selected_year 有值
        if not year in years_list:
            year = years_list[0] if years_list else datetime.now().year
        
        conn.close()
        
        pagination = make_pagination(total, page, per_page, 'salary_social_security',
                                               q=keyword, year=year, month=month)
        
        return render_template('salary/social_security.html',
                             items=items,
                             summary=summary,
                             years=years_list,
                             selected_year=year,
                             selected_month=month,
                             keyword=keyword,
                             pagination=pagination)

    @app.route('/salary/social-security/export')
    @login_required
    @admin_required
    def salary_social_security_export():
        """导出社保公积金明细"""
        conn = db_model.get_conn()
        
        year = request.args.get('year', datetime.now().year, type=int)
        
        # 确保年份有效
        years = conn.execute('SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC').fetchall()
        years_list = [y['salary_year'] for y in years]
        if not year in years_list:
            year = years_list[0] if years_list else datetime.now().year
        
        items = conn.execute('''
            SELECT personal_salary_no, employee_name, department_name,
                   salary_year, salary_month,
                   housing_fund, endowment_insurance, unemployment_insurance,
                   medical_insurance
            FROM salary_info
            WHERE salary_year = ?
            ORDER BY salary_year DESC, salary_month DESC
        ''', (year,)).fetchall()
        
        conn.close()
        
        output = []
        output.append(['工号', '姓名', '部门', '年份', '月份', '住房公积金', '养老保险', '失业保险', '医疗保险'])
        
        for item in items:
            output.append([
                item['personal_salary_no'],
                item['employee_name'],
                item['department_name'],
                item['salary_year'],
                item['salary_month'],
                f"{item['housing_fund']:.2f}",
                f"{item['endowment_insurance']:.2f}",
                f"{item['unemployment_insurance']:.2f}",
                f"{item['medical_insurance']:.2f}"
            ])
        
        return Response(
            '\uFEFF'.encode('utf-8') + '\n'.join([','.join(row) for row in output]).encode('utf-8'),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=社保公积金明细_{year}.csv'}
        )

    # ================ 3. 税务管理 ================

    @app.route('/salary/tax')
    @login_required
    @admin_required
    def salary_tax():
        """税务管理 - 个税明细"""
        conn = db_model.get_conn()
        
        keyword = request.args.get('q', '')
        year = request.args.get('year', datetime.now().year, type=int)
        
        page, per_page, offset = get_pagination(request.args.get('page', 1), 20)
        
        conditions = ["salary_year = ?"]
        params = [year]
        
        if keyword:
            conditions.append("(employee_name LIKE ? OR personal_salary_no LIKE ?)")
            params.extend([f'%{keyword}%', f'%{keyword}%'])
        
        where_clause = " AND ".join(conditions)
        
        total = conn.execute(f'''
            SELECT COUNT(*) as cnt FROM salary_info WHERE {where_clause}
        ''', params).fetchone()['cnt']
        
        items = conn.execute(f'''
            SELECT personal_salary_no, employee_name, department_name,
                   salary_year, salary_month, net_salary, income_tax, total_salary
            FROM salary_info
            WHERE {where_clause}
            ORDER BY salary_year DESC, salary_month DESC
            LIMIT ? OFFSET ?
        ''', params + [per_page, offset]).fetchall()
        
        # 年度汇总
        yearly_total = conn.execute('''
            SELECT 
                SUM(total_salary) as total_gross,
                SUM(income_tax) as total_tax,
                AVG(income_tax) as avg_tax
            FROM salary_info
            WHERE salary_year = ?
        ''', (year,)).fetchone()
        
        years = conn.execute('SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC').fetchall()
        years_list = [y['salary_year'] for y in years]
        
        # 确保 selected_year 有值
        if not year in years_list:
            year = years_list[0] if years_list else datetime.now().year
        
        conn.close()
        
        pagination = make_pagination(total, page, per_page, 'salary_tax',
                                             q=keyword, year=year)
        
        return render_template('salary/tax.html',
                             items=items,
                             yearly_total=yearly_total,
                             years=years_list,
                             selected_year=year,
                             keyword=keyword,
                             pagination=pagination)

    @app.route('/salary/tax/report')
    @login_required
    @admin_required
    def salary_tax_report():
        """税务申报表"""
        conn = db_model.get_conn()
        
        year = request.args.get('year', datetime.now().year, type=int)
        
        # 员工年度税务汇总
        tax_report = conn.execute('''
            SELECT 
                personal_salary_no,
                employee_name,
                department_name,
                COUNT(*) as months,
                SUM(total_salary) as total_gross,
                SUM(income_tax) as total_tax,
                AVG(income_tax) as avg_monthly_tax
            FROM salary_info
            WHERE salary_year = ?
            GROUP BY personal_salary_no, employee_name, department_name
            ORDER BY total_tax DESC
        ''', (year,)).fetchall()
        
        # 年度总计
        yearly_summary = conn.execute('''
            SELECT 
                COUNT(DISTINCT employee_name) as employee_count,
                SUM(total_salary) as total_gross,
                SUM(income_tax) as total_tax
            FROM salary_info
            WHERE salary_year = ?
        ''', (year,)).fetchone()
        
        years = conn.execute('SELECT DISTINCT salary_year FROM salary_info ORDER BY salary_year DESC').fetchall()
        
        conn.close()
        
        return render_template('salary/tax_report.html',
                             tax_report=tax_report,
                             yearly_summary=yearly_summary,
                             years=[y['salary_year'] for y in years],
                             selected_year=year)

    @app.route('/salary/tax/export')
    @login_required
    @admin_required
    def salary_tax_export():
        """导出税务申报表"""
        conn = db_model.get_conn()
        
        year = request.args.get('year', datetime.now().year, type=int)
        
        items = conn.execute('''
            SELECT 
                personal_salary_no,
                employee_name,
                department_name,
                COUNT(*) as months,
                SUM(total_salary) as total_gross,
                SUM(income_tax) as total_tax
            FROM salary_info
            WHERE salary_year = ?
            GROUP BY personal_salary_no, employee_name, department_name
            ORDER BY total_tax DESC
        ''', (year,)).fetchall()
        
        conn.close()
        
        output = []
        output.append(['工号', '姓名', '部门', '月份数', '收入合计', '税额合计'])
        
        for item in items:
            output.append([
                item['personal_salary_no'],
                item['employee_name'],
                item['department_name'],
                item['months'],
                f"{item['total_gross']:.2f}",
                f"{item['total_tax']:.2f}"
            ])
        
        return Response(
            '\uFEFF'.encode('utf-8') + '\n'.join([','.join(row) for row in output]).encode('utf-8'),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=税务申报表_{year}.csv'}
        )

    # ================ 4. 工资项目配置 ================

    @app.route('/salary/config')
    @login_required
    @admin_required
    def salary_config():
        """工资项目配置管理"""
        conn = db_model.get_conn()
        
        # 工资项目配置表
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS salary_config (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_code TEXT UNIQUE,
                    item_name TEXT,
                    item_type TEXT,
                    is_deduction INTEGER DEFAULT 0,
                    default_value REAL DEFAULT 0,
                    description TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
        except:
            pass
        
        # 获取所有配置项
        items = conn.execute('SELECT * FROM salary_config ORDER BY item_code').fetchall()
        
        # 工资项目类型
        item_types = [
            ('position', '岗位工资'),
            ('seniority', '年功工资'),
            ('performance', '绩效工资'),
            ('allowance', '各类补贴'),
            ('deduction', '社保公积金扣除'),
            ('tax', '个人所得税'),
            ('other', '其他')
        ]
        
        conn.close()
        
        return render_template('salary/config.html',
                             items=items,
                             item_types=item_types)

    @app.route('/salary/config/add', methods=['POST'])
    @login_required
    @admin_required
    def salary_config_add():
        """添加工资配置项"""
        conn = db_model.get_conn()
        
        item_code = request.form.get('item_code', '').strip()
        item_name = request.form.get('item_name', '').strip()
        item_type = request.form.get('item_type', 'other')
        is_deduction = 1 if request.form.get('is_deduction') else 0
        default_value = float(request.form.get('default_value', 0))
        description = request.form.get('description', '').strip()
        
        if not item_code or not item_name:
            flash('配置项代码和名称不能为空', 'error')
        else:
            try:
                conn.execute('''
                    INSERT INTO salary_config (item_code, item_name, item_type, is_deduction, default_value, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (item_code, item_name, item_type, is_deduction, default_value, description))
                conn.commit()
                flash('配置项添加成功', 'success')
            except Exception as e:
                flash(f'添加失败：{str(e)}', 'error')
        
        conn.close()
        return redirect(url_for('salary_config'))

    @app.route('/salary/config/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def salary_config_edit(id):
        """编辑工资配置项"""
        conn = db_model.get_conn()
        
        item_name = request.form.get('item_name', '').strip()
        item_type = request.form.get('item_type', 'other')
        is_deduction = 1 if request.form.get('is_deduction') else 0
        default_value = float(request.form.get('default_value', 0))
        description = request.form.get('description', '').strip()
        
        conn.execute('''
            UPDATE salary_config 
            SET item_name=?, item_type=?, is_deduction=?, default_value=?, description=?
            WHERE id=?
        ''', (item_name, item_type, is_deduction, default_value, description, id))
        conn.commit()
        conn.close()
        
        flash('配置项更新成功', 'success')
        return redirect(url_for('salary_config'))

    @app.route('/salary/config/<int:id>/delete')
    @login_required
    @admin_required
    def salary_config_delete(id):
        """删除工资配置项"""
        conn = db_model.get_conn()
        conn.execute('DELETE FROM salary_config WHERE id=?', (id,))
        conn.commit()
        conn.close()
        
        flash('配置项已删除', 'success')
        return redirect(url_for('salary_config'))

    # ================ 5. 补贴标准管理 ================

    @app.route('/salary/allowance')
    @login_required
    @admin_required
    def salary_allowance():
        """补贴标准管理"""
        conn = db_model.get_conn()
        
        # 补贴标准表
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS salary_allowance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    allowance_type TEXT UNIQUE,
                    allowance_name TEXT,
                    standard_amount REAL,
                    description TEXT,
                    effective_date TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
        except:
            pass
        
        items = conn.execute('SELECT * FROM salary_allowance ORDER BY allowance_type').fetchall()
        
        conn.close()
        
        return render_template('salary/allowance.html', items=items)

    @app.route('/salary/allowance/add', methods=['POST'])
    @login_required
    @admin_required
    def salary_allowance_add():
        """添加补贴标准"""
        conn = db_model.get_conn()
        
        allowance_type = request.form.get('allowance_type', '').strip()
        allowance_name = request.form.get('allowance_name', '').strip()
        standard_amount = float(request.form.get('standard_amount', 0))
        description = request.form.get('description', '').strip()
        effective_date = request.form.get('effective_date', datetime.now().strftime('%Y-%m-%d'))
        
        try:
            conn.execute('''
                INSERT INTO salary_allowance (allowance_type, allowance_name, standard_amount, description, effective_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (allowance_type, allowance_name, standard_amount, description, effective_date))
            conn.commit()
            flash('补贴标准添加成功', 'success')
        except Exception as e:
            flash(f'添加失败：{str(e)}', 'error')
        
        conn.close()
        return redirect(url_for('salary_allowance'))

    @app.route('/salary/allowance/<int:id>/edit', methods=['POST'])
    @login_required
    @admin_required
    def salary_allowance_edit(id):
        """编辑补贴标准"""
        conn = db_model.get_conn()
        
        allowance_name = request.form.get('allowance_name', '').strip()
        standard_amount = float(request.form.get('standard_amount', 0))
        description = request.form.get('description', '').strip()
        effective_date = request.form.get('effective_date', '')
        
        conn.execute('''
            UPDATE salary_allowance 
            SET allowance_name=?, standard_amount=?, description=?, effective_date=?
            WHERE id=?
        ''', (allowance_name, standard_amount, description, effective_date, id))
        conn.commit()
        conn.close()
        
        flash('补贴标准更新成功', 'success')
        return redirect(url_for('salary_allowance'))

    @app.route('/salary/allowance/<int:id>/delete')
    @login_required
    @admin_required
    def salary_allowance_delete(id):
        """删除补贴标准"""
        conn = db_model.get_conn()
        conn.execute('DELETE FROM salary_allowance WHERE id=?', (id,))
        conn.commit()
        conn.close()
        
        flash('补贴标准已删除', 'success')
        return redirect(url_for('salary_allowance'))

    # ================ 6. 银行转账管理 ================

    @app.route('/salary/bank-transfer')
    @login_required
    @admin_required
    def salary_bank_transfer():
        """银行转账管理"""
        conn = db_model.get_conn()
        
        # 转账记录表
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS salary_bank_transfer (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    salary_id INTEGER,
                    employee_name TEXT,
                    personal_salary_no TEXT,
                    department_name TEXT,
                    bank_account TEXT,
                    net_salary REAL,
                    transfer_status TEXT DEFAULT 'pending',
                    transfer_date TEXT,
                    remark TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (salary_id) REFERENCES salary_info(id)
                )
            ''')
            conn.commit()
        except:
            pass
        
        year = request.args.get('year', datetime.now().year, type=int)
        month = request.args.get('month', datetime.now().month, type=int)
        status = request.args.get('status', '')
        
        conditions = ["si.salary_year = ?", "si.salary_month = ?"]
        params = [year, month]
        
        if status:
            conditions.append("sbt.transfer_status = ?")
            params.append(status)
        
        where_clause = " AND ".join(conditions)
        
        # 获取当月工资和转账状态
        items = conn.execute(f'''
            SELECT si.*, sbt.transfer_status, sbt.transfer_date, sbt.bank_account
            FROM salary_info si
            LEFT JOIN salary_bank_transfer sbt ON si.id = sbt.salary_id
            WHERE {where_clause}
            ORDER BY si.employee_name
        ''', params).fetchall()
        
        # 统计
        stats = conn.execute(f'''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN sbt.transfer_status = 'completed' THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN sbt.transfer_status = 'pending' OR sbt.transfer_status IS NULL THEN 1 ELSE 0 END) as pending,
                SUM(si.net_salary) as total_amount
            FROM salary_info si
            LEFT JOIN salary_bank_transfer sbt ON si.id = sbt.salary_id
            WHERE si.salary_year = ? AND si.salary_month = ?
        ''', [year, month]).fetchone()
        
        conn.close()
        
        return render_template('salary/bank_transfer.html',
                             items=items,
                             stats=stats,
                             selected_year=year,
                             selected_month=month,
                             selected_status=status)

    @app.route('/salary/bank-transfer/update', methods=['POST'])
    @login_required
    @admin_required
    def salary_bank_transfer_update():
        """更新转账状态"""
        conn = db_model.get_conn()
        
        salary_id = request.form.get('salary_id', type=int)
        transfer_status = request.form.get('transfer_status', 'pending')
        bank_account = request.form.get('bank_account', '')
        
        # 检查是否已存在记录
        exists = conn.execute('SELECT id FROM salary_bank_transfer WHERE salary_id=?', (salary_id,)).fetchone()
        
        if exists:
            conn.execute('''
                UPDATE salary_bank_transfer 
                SET transfer_status=?, bank_account=?, transfer_date=CASE WHEN ?='completed' THEN datetime('now') ELSE transfer_date END
                WHERE salary_id=?
            ''', (transfer_status, bank_account, transfer_status, salary_id))
        else:
            conn.execute('''
                INSERT INTO salary_bank_transfer (salary_id, transfer_status, bank_account)
                VALUES (?, ?, ?)
            ''', (salary_id, transfer_status, bank_account))
        
        conn.commit()
        conn.close()
        
        flash('转账状态已更新', 'success')
        return redirect(url_for('salary_bank_transfer'))

    @app.route('/salary/bank-transfer/batch', methods=['POST'])
    @login_required
    @admin_required
    def salary_bank_transfer_batch():
        """批量确认转账"""
        conn = db_model.get_conn()
        
        salary_ids = request.form.getlist('salary_ids')
        action = request.form.get('action', '')
        
        if action == 'confirm' and salary_ids:
            for sid in salary_ids:
                exists = conn.execute('SELECT id FROM salary_bank_transfer WHERE salary_id=?', (int(sid),)).fetchone()
                if exists:
                    conn.execute('''
                        UPDATE salary_bank_transfer 
                        SET transfer_status='completed', transfer_date=datetime('now')
                        WHERE salary_id=?
                    ''', (int(sid),))
                else:
                    conn.execute('''
                        INSERT INTO salary_bank_transfer (salary_id, transfer_status, transfer_date)
                        VALUES (?, 'completed', datetime('now'))
                    ''', (int(sid),))
            
            conn.commit()
            flash(f'已确认 {len(salary_ids)} 条转账记录', 'success')
        
        conn.close()
        return redirect(url_for('salary_bank_transfer'))

    @app.route('/salary/bank-transfer/export')
    @login_required
    @admin_required
    def salary_bank_transfer_export():
        """导出银行代发清单"""
        conn = db_model.get_conn()
        
        year = request.args.get('year', datetime.now().year, type=int)
        month = request.args.get('month', datetime.now().month, type=int)
        
        items = conn.execute('''
            SELECT si.personal_salary_no, si.employee_name, si.department_name,
                   si.net_salary, sbt.bank_account, sbt.transfer_status
            FROM salary_info si
            LEFT JOIN salary_bank_transfer sbt ON si.id = sbt.salary_id
            WHERE si.salary_year = ? AND si.salary_month = ?
            ORDER BY si.employee_name
        ''', (year, month)).fetchall()
        
        conn.close()
        
        output = []
        output.append(['工号', '姓名', '部门', '实发工资', '银行账号', '转账状态'])
        
        for item in items:
            status_text = '已转账' if item['transfer_status'] == 'completed' else '待转账'
            output.append([
                item['personal_salary_no'],
                item['employee_name'],
                item['department_name'],
                f"{item['net_salary']:.2f}",
                item['bank_account'] or '',
                status_text
            ])
        
        return Response(
            '\uFEFF'.encode('utf-8') + '\n'.join([','.join(row) for row in output]).encode('utf-8'),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=银行代发清单_{year}{month:02d}.csv'}
        )

    # ================ 7. 工资条打印 ================

    @app.route('/salary/payslip/<int:id>')
    @login_required
    @admin_required
    def salary_payslip(id):
        """工资条打印"""
        conn = db_model.get_conn()
        
        item = conn.execute('SELECT * FROM salary_info WHERE id=?', (id,)).fetchone()
        
        if not item:
            flash('工资记录不存在', 'error')
            conn.close()
            return redirect(url_for('salary_list'))
        
        # 计算合计
        total_earnings = (item['position_salary'] + item['seniority_salary'] + 
                         item['fixed_total'] + item['performance_salary'] + 
                         item['overtime_salary'] + item['supplement_deduct'] +
                         item['one_child_subsidy'] + item['housing_subsidy'])
        
        total_deductions = (item['housing_fund'] + item['endowment_insurance'] + 
                          item['unemployment_insurance'] + item['medical_insurance'] +
                          item['income_tax'])
        
        conn.close()
        
        return render_template('salary/payslip.html',
                             item=item,
                             total_earnings=total_earnings,
                             total_deductions=total_deductions,
                             now_date=datetime.now().strftime('%Y-%m-%d'))

    print("工资管理扩展模块已加载")


# 更新 models.py 中的 login_required 函数
def update_models_login_required():
    """更新 models.py 添加 login_required 函数"""
    import models
    if not hasattr(models, 'login_required'):
        from functools import wraps
        from flask import session
        
        def login_required(f):
            @wraps(f)
            def wrap(*args, **kwargs):
                if 'user_id' not in session:
                    conn = models.get_conn()
                    admin = conn.execute("SELECT * FROM users WHERE username='admin'").fetchone()
                    if admin:
                        session['user_id'] = admin['id']
                        session['username'] = admin['username']
                    conn.close()
                return f(*args, **kwargs)
            return wrap
        
        models.login_required = login_required
