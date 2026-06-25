import sqlite3
import datetime

conn = sqlite3.connect('management.db')
cur = conn.cursor()

print('='*70)
print(' '*20 + '多年数据统计报告（2023-2026年）')
print('='*70)

# ========== 1. 考勤数据统计 ==========
print('\n【1. 考勤数据统计】')
cur.execute('''
    SELECT 
        strftime('%Y', attendance_date) as year,
        COUNT(*) as total,
        SUM(CASE WHEN status = '正常' THEN 1 ELSE 0 END) as normal,
        SUM(CASE WHEN status = '迟到' THEN 1 ELSE 0 END) as late,
        SUM(CASE WHEN status = '早退' THEN 1 ELSE 0 END) as early,
        SUM(CASE WHEN status = '旷工' THEN 1 ELSE 0 END) as absent
    FROM attendance 
    GROUP BY strftime('%Y', attendance_date)
    ORDER BY year
''')
attendance_stats = cur.fetchall()
print(f"{'年份':<8}{'总数':<10}{'正常':<10}{'迟到':<10}{'早退':<10}{'旷工':<10}")
for row in attendance_stats:
    print(f"{row[0]:<8}{row[1]:<10}{row[2]:<10}{row[3]:<10}{row[4]:<10}{row[5]:<10}")

# ========== 2. 工资数据统计 ==========
print('\n【2. 工资数据统计】')
cur.execute('''
    SELECT 
        salary_year,
        COUNT(*) as count,
        SUM(total_salary) as total_gross,
        SUM(net_salary) as total_net,
        AVG(net_salary) as avg_net
    FROM salary_info 
    GROUP BY salary_year
    ORDER BY salary_year
''')
salary_stats = cur.fetchall()
print(f"{'年份':<8}{'记录数':<10}{'总工资额':<18}{'实发总额':<18}{'平均实发':<15}")
for row in salary_stats:
    print(f"{row[0]:<8}{row[1]:<10}¥{row[2]:>14,.0f}  ¥{row[3]:>14,.0f}  ¥{row[4]:>11,.0f}")

# ========== 3. 请假数据统计 ==========
print('\n【3. 请假数据统计】')
cur.execute('''
    SELECT 
        strftime('%Y', start_date) as year,
        COUNT(*) as total,
        SUM(days) as total_days,
        SUM(CASE WHEN leave_type = '事假' THEN days ELSE 0 END) as personal,
        SUM(CASE WHEN leave_type = '病假' THEN days ELSE 0 END) as sick,
        SUM(CASE WHEN leave_type = '年假' THEN days ELSE 0 END) as annual
    FROM leave_requests 
    GROUP BY strftime('%Y', start_date)
    ORDER BY year
''')
leave_stats = cur.fetchall()
print(f"{'年份':<8}{'次数':<10}{'总天数':<12}{'事假':<10}{'病假':<10}{'年假':<10}")
for row in leave_stats:
    print(f"{row[0]:<8}{row[1]:<10}{row[2]:<12}{row[3]:<10}{row[4]:<10}{row[5]:<10}")

# ========== 4. 报销数据统计 ==========
print('\n【4. 报销数据统计】')
cur.execute('''
    SELECT 
        strftime('%Y', apply_date) as year,
        COUNT(*) as total,
        SUM(amount) as total_amount,
        SUM(CASE WHEN status = '已批准' THEN amount ELSE 0 END) as approved
    FROM reimbursements 
    GROUP BY strftime('%Y', apply_date)
    ORDER BY year
''')
reimb_stats = cur.fetchall()
print(f"{'年份':<8}{'次数':<10}{'申请总额':<18}{'批准总额':<18}")
for row in reimb_stats:
    print(f"{row[0]:<8}{row[1]:<10}¥{row[2]:>14,.2f}  ¥{row[3]:>14,.2f}")

# ========== 5. 培训数据统计 ==========
print('\n【5. 培训数据统计】')
cur.execute('''
    SELECT 
        strftime('%Y', enrollment_date) as year,
        COUNT(*) as total,
        SUM(CASE WHEN completion_status = '已完成' THEN 1 ELSE 0 END) as completed,
        AVG(score) as avg_score
    FROM training_records
    GROUP BY strftime('%Y', enrollment_date)
    ORDER BY year
''')
training_stats = cur.fetchall()
print(f"{'年份':<8}{'培训人次':<12}{'完成人次':<12}{'平均得分':<12}")
for row in training_stats:
    avg = row[3] if row[3] else 0
    print(f"{row[0]:<8}{row[1]:<12}{row[2]:<12}{avg:>8.1f}")

# ========== 6. 绩效数据统计 ==========
print('\n【6. 绩效数据统计】')
cur.execute('''
    SELECT 
        strftime('%Y', appraisal_date) as year,
        COUNT(*) as total,
        AVG(total_score) as avg_score,
        SUM(CASE WHEN grade = 'A' THEN 1 ELSE 0 END) as grade_a,
        SUM(CASE WHEN grade = 'B' THEN 1 ELSE 0 END) as grade_b,
        SUM(CASE WHEN grade = 'C' THEN 1 ELSE 0 END) as grade_c,
        SUM(CASE WHEN grade = 'D' THEN 1 ELSE 0 END) as grade_d
    FROM performance_appraisals 
    GROUP BY strftime('%Y', appraisal_date)
    ORDER BY year
''')
perf_stats = cur.fetchall()
print(f"{'年份':<8}{'评估次数':<12}{'平均分':<10}{'A级':<8}{'B级':<8}{'C级':<8}{'D级':<8}")
for row in perf_stats:
    print(f"{row[0]:<8}{row[1]:<12}{row[2]:>8.1f}  {row[3]:<8}{row[4]:<8}{row[5]:<8}{row[6]:<8}")

# ========== 7. 设备维护统计 ==========
print('\n【7. 设备维护统计】')
cur.execute('''
    SELECT 
        strftime('%Y', maintenance_date) as year,
        COUNT(*) as total,
        SUM(maintenance_cost) as total_cost,
        AVG(maintenance_cost) as avg_cost
    FROM asset_maintenance 
    GROUP BY strftime('%Y', maintenance_date)
    ORDER BY year
''')
maint_stats = cur.fetchall()
print(f"{'年份':<8}{'维护次数':<12}{'总费用':<18}{'平均费用':<15}")
for row in maint_stats:
    print(f"{row[0]:<8}{row[1]:<12}¥{row[2]:>14,.2f}  ¥{row[3]:>11,.2f}")

# ========== 8. 总体数据量统计 ==========
print('\n【8. 总体数据量统计】')
cur.execute('SELECT COUNT(*) FROM attendance')
total_attendance = cur.fetchone()[0]
cur.execute('SELECT COUNT(*) FROM salary_info')
total_salary = cur.fetchone()[0]
cur.execute('SELECT COUNT(*) FROM leave_requests')
total_leave = cur.fetchone()[0]
cur.execute('SELECT COUNT(*) FROM reimbursements')
total_reimb = cur.fetchone()[0]
cur.execute('SELECT COUNT(*) FROM training_records')
total_training = cur.fetchone()[0]
cur.execute('SELECT COUNT(*) FROM performance_appraisals')
total_performance = cur.fetchone()[0]

print(f"  考勤记录: {total_attendance:,} 条")
print(f"  工资记录: {total_salary:,} 条")
print(f"  请假记录: {total_leave:,} 条")
print(f"  报销记录: {total_reimb:,} 条")
print(f"  培训记录: {total_training:,} 条")
print(f"  绩效评估: {total_performance:,} 条")
print(f"  {'总计':<10} {total_attendance + total_salary + total_leave + total_reimb + total_training + total_performance:,} 条")

print('\n' + '='*70)
print(' '*25 + '报告生成完毕')
print('='*70)

conn.close()
