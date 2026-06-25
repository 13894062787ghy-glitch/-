import sqlite3
from datetime import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

employees = [
    ('EMP001', '张三', '技术部', 8000),
    ('EMP002', '李四', '销售部', 6500),
    ('EMP003', '王五', '财务部', 7000),
    ('EMP004', '赵六', '人力资源部', 6000),
    ('EMP005', '孙七', '生产部', 5500),
    ('EMP006', '周八', '技术部', 9000),
    ('EMP007', '吴九', '采购部', 6200),
    ('EMP008', '郑十', '质检部', 5800),
    ('003', '霍思奇', '管理部', 12000),
]

year = 2024
month = 6

for emp_no, emp_name, dept, base_salary in employees:
    position_salary = base_salary * 0.6
    seniority_salary = min(base_salary * 0.1, 500)
    performance_salary = base_salary * 0.2
    overtime_salary = 0
    supplement_deduct = 0
    one_child_subsidy = 0
    housing_subsidy = 300
    
    housing_fund = base_salary * 0.08
    endowment_insurance = base_salary * 0.08
    unemployment_insurance = base_salary * 0.005
    medical_insurance = base_salary * 0.02
    income_tax = max(0, (base_salary - 5000) * 0.03)
    
    fixed_total = position_salary + seniority_salary
    total_salary = fixed_total + performance_salary + overtime_salary + supplement_deduct + one_child_subsidy + housing_subsidy
    deduct = housing_fund + endowment_insurance + unemployment_insurance + medical_insurance + income_tax
    net_salary = total_salary - deduct
    
    cur.execute('''INSERT INTO salary_info 
        (personal_salary_no, department_no, department_name, employee_name,
        salary_year, salary_month, position_salary, seniority_salary, fixed_total,
        performance_salary, overtime_salary, supplement_deduct, one_child_subsidy,
        housing_subsidy, housing_fund, endowment_insurance, unemployment_insurance,
        medical_insurance, income_tax, total_salary, net_salary)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
        emp_no, 'D001', dept, emp_name,
        year, month, round(position_salary, 2), round(seniority_salary, 2), round(fixed_total, 2),
        round(performance_salary, 2), overtime_salary, supplement_deduct, one_child_subsidy,
        housing_subsidy, round(housing_fund, 2), round(endowment_insurance, 2), round(unemployment_insurance, 2),
        round(medical_insurance, 2), round(income_tax, 2), round(total_salary, 2), round(net_salary, 2)
    ))

conn.commit()
print(f"已为 {len(employees)} 名员工添加了 {year} 年 {month} 月的工资记录")
conn.close()