import urllib.request

# 测试基本连接
print("测试基本连接...")
try:
    response = urllib.request.urlopen('http://127.0.0.1:5000/', timeout=5)
    print(f"主页面状态: {response.getcode()}")
    content = response.read(500).decode('utf-8')
    print(f"页面内容前500字符:\n{content[:500]}")
except Exception as e:
    print(f"连接失败: {str(e)}")
