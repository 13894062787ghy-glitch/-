"""
数据导出模块 - 支持 Excel 导出
"""
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from flask import send_file


def create_excel(headers, data, title='导出数据', sheet_name='Sheet1'):
    """
    创建 Excel 文件
    
    Args:
        headers: 表头列表 [('字段名', '显示名', width), ...]
        data: 数据列表（字典或列表）
        title: 标题
        sheet_name: 工作表名
    
    Returns:
        BytesIO: 文件对象
    """
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    
    header_font = Font(bold=True, size=11, color='FFFFFF')
    header_fill = PatternFill(start_color='8B5CF6', end_color='8B5CF6', fill_type='solid')
    header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
    center_align = Alignment(horizontal='center', vertical='center')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    header_keys = []
    for col_idx, header in enumerate(headers, 1):
        key = header[0] if len(header) > 0 else ''
        display_name = header[1] if len(header) > 1 else key
        width = header[2] if len(header) > 2 else 15
        
        header_keys.append(key)
        
        cell = ws.cell(row=1, column=col_idx, value=display_name)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, key in enumerate(header_keys, 1):
            if isinstance(row_data, dict):
                value = row_data.get(key, '')
            else:
                value = row_data[col_idx - 1] if col_idx - 1 < len(row_data) else ''
            
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = cell_align
            cell.border = thin_border
            
            if isinstance(value, (int, float)):
                cell.alignment = center_align
    
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


def export_excel_response(headers, data, filename='export.xlsx'):
    """导出 Excel 响应"""
    output = create_excel(headers, data, filename)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )


def export_salary_excel(salary_data):
    """导出工资信息 Excel"""
    headers = [
        ('id', 'ID', 8),
        ('personal_salary_no', '工号', 20),
        ('employee_name', '姓名', 12),
        ('department_name', '部门', 15),
        ('position_salary', '岗位工资', 12),
        ('seniority_salary', '工龄工资', 12),
        ('performance_salary', '绩效工资', 12),
        ('total_salary', '应发工资', 12),
        ('housing_fund', '公积金', 12),
        ('endowment_insurance', '养老保险', 12),
        ('medical_insurance', '医疗保险', 12),
        ('unemployment_insurance', '失业保险', 10),
        ('income_tax', '个税', 10),
        ('net_salary', '实发工资', 12),
        ('salary_year', '年', 6),
        ('salary_month', '月', 6),
    ]
    return export_excel_response(headers, salary_data, '工资信息.xlsx')


def export_employee_excel(employee_data):
    """导出员工信息 Excel"""
    headers = [
        ('id', 'ID', 8),
        ('employee_no', '工号', 15),
        ('employee_name', '姓名', 12),
        ('gender', '性别', 8),
        ('department', '部门', 15),
        ('position', '职位', 15),
        ('phone', '电话', 15),
        ('email', '邮箱', 25),
        ('entry_date', '入职日期', 12),
        ('status', '状态', 10),
    ]
    return export_excel_response(headers, employee_data, '员工信息.xlsx')


def export_attendance_excel(attendance_data):
    """导出考勤信息 Excel"""
    headers = [
        ('id', 'ID', 8),
        ('employee_no', '工号', 15),
        ('employee_name', '姓名', 12),
        ('department', '部门', 15),
        ('attendance_date', '日期', 12),
        ('status', '状态', 10),
        ('check_in_time', '上班时间', 12),
        ('check_out_time', '下班时间', 12),
        ('remark', '备注', 20),
    ]
    return export_excel_response(headers, attendance_data, '考勤信息.xlsx')


def export_department_excel(department_data):
    """导出部门信息 Excel"""
    headers = [
        ('id', 'ID', 8),
        ('department_no', '部门编号', 15),
        ('department_name', '部门名称', 20),
        ('manager', '负责人', 12),
        ('phone', '联系电话', 15),
        ('employee_count', '人数', 10),
        ('description', '描述', 30),
    ]
    return export_excel_response(headers, department_data, '部门信息.xlsx')
