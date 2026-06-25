from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # 测试主页面
    print("正在测试主页面...")
    page.goto('http://127.0.0.1:5000')
    page.wait_for_load_state('networkidle')
    
    # 检查页面标题
    print(f"页面标题: {page.title()}")
    
    # 截图主页面
    page.screenshot(path='d:/test_home.png', full_page=True)
    print("已保存主页面截图: d:/test_home.png")
    
    # 检查招聘管理模块
    print("\n正在测试招聘管理模块...")
    page.goto('http://127.0.0.1:5000/recruitment/positions')
    page.wait_for_load_state('networkidle')
    page.screenshot(path='d:/test_recruitment.png', full_page=True)
    print("已保存招聘管理截图: d:/test_recruitment.png")
    
    # 检查培训管理模块
    print("\n正在测试培训管理模块...")
    page.goto('http://127.0.0.1:5000/training/courses')
    page.wait_for_load_state('networkidle')
    page.screenshot(path='d:/test_training.png', full_page=True)
    print("已保存培训管理截图: d:/test_training.png")
    
    # 检查绩效管理模块
    print("\n正在测试绩效管理模块...")
    page.goto('http://127.0.0.1:5000/performance/appraisals')
    page.wait_for_load_state('networkidle')
    page.screenshot(path='d:/test_performance.png', full_page=True)
    print("已保存绩效管理截图: d:/test_performance.png")
    
    # 检查固定资产管理模块
    print("\n正在测试固定资产管理模块...")
    page.goto('http://127.0.0.1:5000/assets/list')
    page.wait_for_load_state('networkidle')
    page.screenshot(path='d:/test_assets.png', full_page=True)
    print("已保存固定资产管理截图: d:/test_assets.png")
    
    browser.close()
    print("\n所有测试完成！")
