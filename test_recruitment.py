import urllib.request

# 测试招聘管理页面
print("测试招聘管理页面...")
try:
    response = urllib.request.urlopen('http://127.0.0.1:5000/recruitment/positions', timeout=5)
    print(f"状态: {response.getcode()}")
    content = response.read(2000).decode('utf-8')
    print(f"页面内容前2000字符:\n{content[:2000]}")
except urllib.error.HTTPError as e:
    print(f"HTTP错误: {e.code}")
    print(f"错误信息: {e.read().decode('utf-8')[:500]}")
except Exception as e:
    print(f"连接失败: {str(e)}")
