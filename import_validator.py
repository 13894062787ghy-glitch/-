"""
数据导入校验模块
"""
import os
import csv
import re
from datetime import datetime


class ImportValidator:
    """导入数据校验器"""
    
    def __init__(self, template_type='salary'):
        self.template_type = template_type
        self.errors = []
        self.warnings = []
        self.valid_rows = 0
    
    def validate_file(self, file_path):
        """
        校验导入文件
        
        Returns:
            dict: {
                valid: bool,
                total_rows: int,
                valid_rows: int,
                errors: [...],
                warnings: [...]
            }
        """
        self.errors = []
        self.warnings = []
        
        try:
            with open(file_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
            except Exception as e:
                self.errors.append({
                    'row': 0,
                    'field': 'file',
                    'error': f'文件编码不支持: {e}'
                })
                return self._result(0)
        except Exception as e:
            self.errors.append({
                'row': 0,
                'field': 'file',
                'error': f'文件读取失败: {e}'
            })
            return self._result(0)
        
        if not rows:
            self.errors.append({
                'row': 0,
                'field': 'file',
                'error': '文件为空'
            })
            return self._result(0)
        
        validators = {
            'salary': self._validate_salary,
            'employee': self._validate_employee,
            'attendance': self._validate_attendance,
        }
        
        validator = validators.get(self.template_type)
        if not validator:
            self.errors.append({
                'row': 0,
                'field': 'template',
                'error': f'不支持的模板类型: {self.template_type}'
            })
            return self._result(len(rows))
        
        for idx, row in enumerate(rows, 2):
            validator(idx, row)
        
        error_rows = set(e['row'] for e in self.errors if e['row'] > 0)
        self.valid_rows = len(rows) - len(error_rows)
        
        return self._result(len(rows))
    
    def _result(self, total):
        return {
            'valid': len(self.errors) == 0,
            'total_rows': total,
            'valid_rows': self.valid_rows,
            'error_count': len(self.errors),
            'warning_count': len(self.warnings),
            'errors': self.errors[:100],
            'warnings': self.warnings[:50],
        }
    
    def _add_error(self, row, field, error):
        self.errors.append({'row': row, 'field': field, 'error': error})
    
    def _add_warning(self, row, field, warning):
        self.warnings.append({'row': row, 'field': field, 'warning': warning})
    
    def _validate_salary(self, row_num, row):
        """校验工资数据"""
        required = ['personal_salary_no', 'employee_name', 
                    'salary_year', 'salary_month']
        
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        numeric_fields = [
            'position_salary', 'seniority_salary', 'fixed_total',
            'performance_salary', 'overtime_salary', 'supplement_deduct',
            'one_child_subsidy', 'housing_subsidy', 'housing_fund',
            'endowment_insurance', 'unemployment_insurance',
            'medical_insurance', 'income_tax', 'total_salary', 'net_salary'
        ]
        for field in numeric_fields:
            value = row.get(field, '')
            if value and str(value).strip():
                try:
                    float(value)
                except ValueError:
                    self._add_error(row_num, field, '必须是数字')
        
        year = row.get('salary_year', '')
        if year and str(year).strip():
            try:
                y = int(year)
                if y < 2000 or y > 2100:
                    self._add_error(row_num, 'salary_year', '年份范围不合理')
            except ValueError:
                self._add_error(row_num, 'salary_year', '年份必须是整数')
        
        month = row.get('salary_month', '')
        if month and str(month).strip():
            try:
                m = int(month)
                if m < 1 or m > 12:
                    self._add_error(row_num, 'salary_month', '月份必须在1-12之间')
            except ValueError:
                self._add_error(row_num, 'salary_month', '月份必须是整数')
    
    def _validate_employee(self, row_num, row):
        """校验员工数据"""
        required = ['employee_no', 'name', 'department', 'position']
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        phone = row.get('phone', '')
        if phone and str(phone).strip():
            if not re.match(r'^1[3-9]\d{9}$', str(phone).strip()):
                self._add_warning(row_num, 'phone', '手机号格式可能不正确')
        
        email = row.get('email', '')
        if email and str(email).strip():
            if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', str(email).strip()):
                self._add_warning(row_num, 'email', '邮箱格式可能不正确')
        
        entry_date = row.get('entry_date', '')
        if entry_date and str(entry_date).strip():
            date_str = str(entry_date).strip()
            try:
                datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                try:
                    datetime.strptime(date_str, '%Y/%m/%d')
                except ValueError:
                    self._add_error(row_num, 'entry_date', '日期格式应为 YYYY-MM-DD')
    
    def _validate_attendance(self, row_num, row):
        """校验考勤数据"""
        required = ['employee_no', 'attendance_date', 'status']
        for field in required:
            if not row.get(field) or str(row[field]).strip() == '':
                self._add_error(row_num, field, '必填字段不能为空')
        
        date_str = row.get('attendance_date', '')
        if date_str and str(date_str).strip():
            date_val = str(date_str).strip()
            try:
                datetime.strptime(date_val, '%Y-%m-%d')
            except ValueError:
                try:
                    datetime.strptime(date_val, '%Y/%m/%d')
                except ValueError:
                    self._add_error(row_num, 'attendance_date', '日期格式应为 YYYY-MM-DD')
        
        status = row.get('status', '')
        valid_statuses = ['正常', '迟到', '早退', '旷工', '请假', '出差', '加班']
        if status and status not in valid_statuses:
            self._add_warning(row_num, 'status', f'状态值不标准，有效值: {", ".join(valid_statuses)}')


def validate_import(file_path, template_type='salary'):
    """便捷函数：校验导入文件"""
    validator = ImportValidator(template_type)
    return validator.validate_file(file_path)
