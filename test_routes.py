import urllib.request
import urllib.error

urls = [
    ('招聘管理-职位列表', 'http://127.0.0.1:5000/recruitment/positions'),
    ('招聘管理-简历列表', 'http://127.0.0.1:5000/recruitment/resumes'),
    ('招聘管理-面试列表', 'http://127.0.0.1:5000/recruitment/interviews'),
    ('培训管理-课程列表', 'http://127.0.0.1:5000/training/courses'),
    ('培训管理-记录列表', 'http://127.0.0.1:5000/training/records'),
    ('培训管理-资料列表', 'http://127.0.0.1:5000/training/materials'),
    ('绩效管理-考核列表', 'http://127.0.0.1:5000/performance/appraisals'),
    ('绩效管理-指标列表', 'http://127.0.0.1:5000/performance/indicators'),
    ('绩效管理-目标列表', 'http://127.0.0.1:5000/performance/objectives'),
    ('固定资产-资产列表', 'http://127.0.0.1:5000/assets/list'),
    ('固定资产-折旧列表', 'http://127.0.0.1:5000/assets/depreciation'),
    ('固定资产-维修列表', 'http://127.0.0.1:5000/assets/maintenance'),
]

print("正在测试所有新模块的路由...\n")

for name, url in urls:
    try:
        response = urllib.request.urlopen(url, timeout=5)
        status = response.getcode()
        if status == 200:
            print(f"✓ {name}: 正常 (200)")
        else:
            print(f"✗ {name}: 错误 ({status})")
    except urllib.error.HTTPError as e:
        print(f"✗ {name}: HTTP错误 ({e.code})")
    except Exception as e:
        print(f"✗ {name}: 连接失败 - {str(e)}")

print("\n测试完成！")
