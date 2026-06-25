import urllib.request
import urllib.error
import urllib.parse
import http.cookiejar

# 创建cookie处理器
cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

def test_url(name, url):
    try:
        response = opener.open(url, timeout=5)
        status = response.getcode()
        if status == 200:
            return f"✓ {name}: 正常 (200)"
        else:
            return f"✗ {name}: 错误 ({status})"
    except urllib.error.HTTPError as e:
        return f"✗ {name}: HTTP错误 ({e.code})"
    except Exception as e:
        return f"✗ {name}: 连接失败 - {str(e)}"

# 先登录
print("正在登录...")
login_data = urllib.parse.urlencode({
    'username': 'admin',
    'password': '123456'
}).encode('utf-8')

try:
    login_response = opener.open('http://127.0.0.1:5000/login', data=login_data, timeout=5)
    print(f"登录状态: {login_response.getcode()}")
except Exception as e:
    print(f"登录失败: {str(e)}")

# 测试所有新模块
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

print("\n正在测试所有新模块的路由...\n")

for name, url in urls:
    result = test_url(name, url)
    print(result)

print("\n测试完成！")
