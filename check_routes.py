"""检查系统功能路由是否正常"""
import re
from urllib.request import urlopen, Request
from urllib.error import URLError
import http.cookiejar

BASE_URL = "http://127.0.0.1:5000"

# 创建Cookie处理器
cj = http.cookiejar.CookieJar()
opener = __import__('urllib.request', fromlist=['build_opener', 'HTTPCookieProcessor']).build_opener(
    __import__('urllib.request', fromlist=['HTTPCookieProcessor']).HTTPCookieProcessor(cj)
)

# 登录为管理员
print("正在登录为管理员...")
login_data = "username=admin&password=123456".encode('utf-8')
req = Request(f"{BASE_URL}/login", data=login_data, headers={'Content-Type': 'application/x-www-form-urlencoded'})
try:
    resp = opener.open(req)
    print(f"登录状态: {resp.status}")
except Exception as e:
    print(f"登录失败: {e}")
    exit(1)

# 检查 layout.html 中的所有链接
with open("templates/layout.html", "r", encoding="utf-8") as f:
    content = f.read()

# 提取所有 url_for 调用
url_pattern = r"url_for\('([^']+)'\)"
url_functions = re.findall(url_pattern, content)

unique_funcs = sorted(set(url_functions))
print(f"\n找到 {len(unique_funcs)} 个路由函数引用:")
print("-" * 60)

# 检查路由是否存在
from app import app

errors = []
for func in unique_funcs:
    try:
        with app.test_request_context():
            from flask import url_for
            url = url_for(func)
            print(f"✓ {func} -> {url}")
    except Exception as e:
        errors.append((func, str(e)))
        print(f"✗ {func}: {e}")

print("\n" + "=" * 60)
print(f"检查完成，共 {len(unique_funcs)} 个路由")
if errors:
    print(f"发现 {len(errors)} 个问题:")
    for func, err in errors:
        print(f"  - {func}: {err}")
else:
    print("所有路由函数检查通过！")
