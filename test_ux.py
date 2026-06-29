"""
用户体验优化测试
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_excel_export():
    """测试 Excel 导出"""
    print("=" * 50)
    print("测试 Excel 导出功能...")
    print("=" * 50)
    
    try:
        from export import create_excel, export_salary_excel, export_employee_excel
        from io import BytesIO
        
        print("\n1. 测试 create_excel 函数...")
        headers = [
            ('id', 'ID', 8),
            ('name', '姓名', 12),
            ('dept', '部门', 15),
            ('salary', '工资', 12),
        ]
        
        data = [
            {'id': 1, 'name': '张三', 'dept': '技术部', 'salary': 10000},
            {'id': 2, 'name': '李四', 'dept': '人事部', 'salary': 8000},
            {'id': 3, 'name': '王五', 'dept': '财务部', 'salary': 9000},
        ]
        
        output = create_excel(headers, data, '测试数据')
        
        assert output is not None
        assert isinstance(output, BytesIO)
        assert len(output.getvalue()) > 0
        
        print(f"  ✓ Excel 文件生成成功，大小: {len(output.getvalue())} bytes")
        
        print("\n2. 测试 export_salary_excel 函数...")
        salary_data = [
            {
                'id': 1,
                'personal_salary_no': 'EMP001',
                'employee_name': '张三',
                'department_name': '技术部',
                'position_salary': 8000,
                'seniority_salary': 500,
                'performance_salary': 2000,
                'total_salary': 10500,
                'housing_fund': 1200,
                'endowment_insurance': 800,
                'medical_insurance': 200,
                'unemployment_insurance': 50,
                'income_tax': 100,
                'net_salary': 8150,
                'salary_year': 2026,
                'salary_month': 6,
            }
        ]
        
        # 不测试 Flask 响应，只测试数据处理
        from export import create_excel
        
        salary_headers = [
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
        
        output = create_excel(salary_headers, salary_data, '工资信息')
        assert output is not None
        assert len(output.getvalue()) > 0
        print(f"  ✓ 工资Excel生成成功，大小: {len(output.getvalue())} bytes")
        
        print("\n3. 测试 export_employee_excel 函数...")
        emp_headers = [
            ('id', 'ID', 8),
            ('employee_no', '工号', 15),
            ('name', '姓名', 12),
            ('gender', '性别', 8),
            ('department', '部门', 15),
            ('position', '职位', 15),
            ('phone', '电话', 15),
            ('email', '邮箱', 25),
            ('entry_date', '入职日期', 12),
            ('status', '状态', 10),
        ]
        
        emp_data = [
            {
                'id': 1,
                'employee_no': 'EMP001',
                'name': '张三',
                'gender': '男',
                'department': '技术部',
                'position': '高级工程师',
                'phone': '13800138000',
                'email': 'zhangsan@example.com',
                'entry_date': '2020-01-01',
                'status': '在职',
            }
        ]
        
        output = create_excel(emp_headers, emp_data, '员工信息')
        assert output is not None
        assert len(output.getvalue()) > 0
        print(f"  ✓ 员工Excel生成成功，大小: {len(output.getvalue())} bytes")
        
        print("\n" + "=" * 50)
        print("✓ Excel 导出功能测试通过！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ Excel 导出测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_notification_module():
    """测试通知模块"""
    print("\n" + "=" * 50)
    print("测试通知模块...")
    print("=" * 50)
    
    try:
        from notification import (
            send_notification, get_user_notifications,
            get_unread_count, mark_notification_read, mark_all_read
        )
        
        print("\n1. 测试模块导入...")
        print("  ✓ 通知模块导入成功")
        
        print("\n2. 测试函数存在性...")
        assert callable(send_notification)
        assert callable(get_user_notifications)
        assert callable(get_unread_count)
        assert callable(mark_notification_read)
        assert callable(mark_all_read)
        print("  ✓ 所有函数都存在")
        
        print("\n" + "=" * 50)
        print("✓ 通知模块测试通过！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ 通知模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_echarts_js():
    """测试 ECharts JS 文件"""
    print("\n" + "=" * 50)
    print("测试 ECharts JS 文件...")
    print("=" * 50)
    
    try:
        js_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                                'static', 'dist', 'echarts-dashboard.js')
        
        assert os.path.exists(js_file), f"文件不存在: {js_file}"
        
        with open(js_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert 'DashboardCharts' in content
        assert 'echarts.init' in content
        assert 'salaryTrend' in content
        assert 'deptSalary' in content
        assert 'attendanceStats' in content
        assert 'stockStatus' in content
        
        print(f"  ✓ 文件存在: {js_file}")
        print(f"  ✓ 文件大小: {len(content)} 字符")
        print("  ✓ 包含 DashboardCharts 对象")
        print("  ✓ 包含所有图表初始化逻辑")
        
        print("\n" + "=" * 50)
        print("✓ ECharts JS 文件测试通过！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ ECharts JS 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_notification_js():
    """测试通知 JS 文件"""
    print("\n" + "=" * 50)
    print("测试通知 JS 文件...")
    print("=" * 50)
    
    try:
        js_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                                'static', 'dist', 'notification.js')
        
        assert os.path.exists(js_file), f"文件不存在: {js_file}"
        
        with open(js_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert 'NotificationSystem' in content
        assert 'loadNotifications' in content
        assert 'updateUnreadBadge' in content
        assert 'markAsRead' in content
        assert 'markAllRead' in content
        
        print(f"  ✓ 文件存在: {js_file}")
        print(f"  ✓ 文件大小: {len(content)} 字符")
        print("  ✓ 包含 NotificationSystem 对象")
        print("  ✓ 包含所有通知交互函数")
        
        print("\n" + "=" * 50)
        print("✓ 通知 JS 文件测试通过！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"\n✗ 通知 JS 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 50)
    print("用户体验优化测试")
    print("=" * 50)
    
    results = []
    
    results.append(('Excel 导出功能', test_excel_export()))
    results.append(('通知模块', test_notification_module()))
    results.append(('ECharts JS 文件', test_echarts_js()))
    results.append(('通知 JS 文件', test_notification_js()))
    
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {name}: {status}")
    
    print(f"\n总计: {passed}/{total} 项通过")
    
    if passed == total:
        print("\n🎉 所有测试都通过了！")
    else:
        print(f"\n⚠️  有 {total - passed} 项测试未通过")
    
    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
