"""
单元测试 - 核心功能测试
运行: pytest test_app.py -v
"""
import pytest
import os
import sys
import tempfile
import shutil

# 设置测试环境
os.environ['TESTING'] = '1'

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import models
import security
from security import csrf, login_throttle, LoginLogger, OperationLogger, check_password_strength
from utils import (
    ExcelHandler, AttachmentHandler, MessageCenter,
    BackupManager, GlobalSearch, AIAssistant, clear_cache
)


@pytest.fixture(scope='session', autouse=True)
def setup_test_db():
    """使用临时数据库进行测试"""
    global models
    test_dir = tempfile.mkdtemp(prefix='zhizhen_test_')
    test_db = os.path.join(test_dir, 'test_management.db')
    # 备份原始DB_PATH
    original_db = models.DB_PATH
    models.DB_PATH = test_db
    # 重新初始化
    models.init_db()
    yield
    # 恢复
    models.DB_PATH = original_db
    shutil.rmtree(test_dir, ignore_errors=True)


@pytest.fixture
def client():
    """创建Flask测试客户端"""
    import app as app_module
    app_module.app.config['TESTING'] = True
    app_module.app.config['WTF_CSRF_ENABLED'] = False
    with app_module.app.test_client() as c:
        yield c


@pytest.fixture
def admin_user():
    """管理员登录会话"""
    import app as app_module
    with app_module.app.test_client() as c:
        c.post('/login', data={'username': 'admin', 'password': '123456'})
        yield c


@pytest.fixture
def employee_user():
    """员工登录会话"""
    import app as app_module
    with app_module.app.test_client() as c:
        c.post('/login', data={'username': 'emp001', 'password': '123456'})
        yield c


# ================ 数据库测试 ================
class TestDatabase:
    """数据库基础测试"""

    def test_db_initialized(self):
        conn = models.get_conn()
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()]
        assert 'users' in tables
        assert 'salary_info' in tables
        assert 'operation_logs' in tables
        assert 'login_logs' in tables
        conn.close()

    def test_users_table(self):
        conn = models.get_conn()
        rows = conn.execute("SELECT * FROM users").fetchall()
        assert len(rows) >= 2  # 至少admin和emp001
        conn.close()

    def test_indexes_created(self):
        """测试索引已创建"""
        conn = models.get_conn()
        indexes = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='index'"
        ).fetchall()]
        assert 'idx_users_username' in indexes
        assert 'idx_salary_no' in indexes
        conn.close()


# ================ 安全测试 ================
class TestSecurity:
    """安全模块测试"""

    def test_password_strength(self):
        ok, msg = check_password_strength('123')
        assert not ok
        assert '长度' in msg

        ok, msg = check_password_strength('abcdefgh')
        assert not ok  # 只有小写，类型不够

        ok, msg = check_password_strength('Abc12345')
        assert ok

    def test_csrf_token(self):
        token = csrf.generate_token()
        assert token
        assert len(token) > 20
        assert csrf.validate_token(token)
        assert not csrf.validate_token('wrong-token')
        assert not csrf.validate_token(None)

    def test_login_throttle_lockout(self):
        """登录失败5次后锁定"""
        login_throttle._attempts.clear()
        for i in range(5):
            login_throttle.record_failure('testuser', '127.0.0.1')
        is_locked, remaining = login_throttle.is_locked('testuser', '127.0.0.1')
        assert is_locked
        assert remaining > 0

    def test_login_throttle_success_clears(self):
        """登录成功清空记录"""
        login_throttle._attempts.clear()
        login_throttle.record_failure('testuser2', '127.0.0.1')
        login_throttle.record_success('testuser2', '127.0.0.1')
        is_locked, _ = login_throttle.is_locked('testuser2', '127.0.0.1')
        assert not is_locked

    def test_operation_log(self):
        OperationLogger.log(1, 'test', 'create', 'test_module', 'test detail')
        rows, total = OperationLogger.get_logs(username='test')
        assert total >= 1
        assert any(r['action'] == 'create' for r in rows)


# ================ AI助手测试 ================
class TestAI:
    """AI助手测试"""

    def test_ask_keyword_match(self):
        result = AIAssistant.ask('怎么请假？')
        assert result['success']
        assert '请假' in result['response']

    def test_ask_salary(self):
        result = AIAssistant.ask('我的工资怎么查')
        assert '工资' in result['response']

    def test_ask_default(self):
        result = AIAssistant.ask('asdfqwer')
        assert result['success']
        assert '智能助手' in result['response']


# ================ 消息中心测试 ================
class TestMessage:
    """消息中心测试"""

    def test_send_message(self):
        MessageCenter.send(None, 1, '测试标题', '测试内容')
        rows, total = MessageCenter.get_inbox(1, limit=10)
        assert total >= 1

    def test_broadcast(self):
        count = MessageCenter.broadcast('广播测试', '内容', 'system', 'all')
        assert count >= 2  # 至少发给admin和emp001

    def test_unread_count(self):
        count = MessageCenter.unread_count(1)
        assert count >= 0


# ================ 全局搜索测试 ================
class TestGlobalSearch:
    """全局搜索测试"""

    def test_search_short_query(self):
        results = GlobalSearch.search('a')
        assert results == []

    def test_search_long_query(self):
        results = GlobalSearch.search('admin')
        # 可能为空数据库，返回空列表也正常
        assert isinstance(results, list)


# ================ 路由测试 ================
class TestRoutes:
    """路由测试"""

    def test_health_check(self, client):
        rv = client.get('/api/health')
        assert rv.status_code == 200
        data = rv.get_json()
        assert data['status'] == 'ok'

    def test_login_page(self, client):
        rv = client.get('/login')
        assert rv.status_code == 200
        assert '智臻' in rv.data.decode('utf-8')

    def test_login_success(self, client):
        rv = client.post('/login', data={'username': 'admin', 'password': '123456'}, follow_redirects=True)
        assert rv.status_code == 200

    def test_login_fail(self, client):
        rv = client.post('/login', data={'username': 'admin', 'password': 'wrong'})
        assert rv.status_code == 200
        assert '密码错误' in rv.data.decode('utf-8') or '锁定' in rv.data.decode('utf-8')

    def test_dashboard_requires_login(self, client):
        rv = client.get('/')
        assert rv.status_code == 302  # 重定向到登录

    def test_admin_dashboard(self, admin_user):
        rv = admin_user.get('/')
        assert rv.status_code == 200

    def test_employee_dashboard(self, employee_user):
        rv = employee_user.get('/')
        assert rv.status_code == 200

    def test_big_dashboard_admin(self, admin_user):
        rv = admin_user.get('/admin/dashboard_big')
        assert rv.status_code == 200

    def test_big_dashboard_employee_denied(self, employee_user):
        rv = employee_user.get('/admin/dashboard_big', follow_redirects=True)
        # 员工访问管理员页面应被拒绝
        assert rv.status_code == 200
        assert '权限' in rv.data.decode('utf-8')

    def test_ai_assistant(self, admin_user):
        rv = admin_user.get('/ai/assistant')
        assert rv.status_code == 200

    def test_search(self, admin_user):
        rv = admin_user.get('/api/search?q=test')
        assert rv.status_code == 200
        data = rv.get_json()
        assert 'results' in data

    def test_announcement_list(self, admin_user):
        rv = admin_user.get('/announcement/list')
        assert rv.status_code == 200

    def test_backup_page(self, admin_user):
        rv = admin_user.get('/admin/backup')
        assert rv.status_code == 200

    def test_operation_logs(self, admin_user):
        rv = admin_user.get('/admin/logs/operation')
        assert rv.status_code == 200

    def test_unread_count_api(self, admin_user):
        rv = admin_user.get('/api/message/unread_count')
        assert rv.status_code == 200

    def test_theme_switch(self, admin_user):
        rv = admin_user.post('/api/theme', json={'theme': 'dark'})
        assert rv.status_code == 200
        assert rv.get_json()['theme'] == 'dark'

    def test_ai_ask(self, admin_user):
        rv = admin_user.post('/api/ai/ask', json={'question': '怎么请假？'})
        assert rv.status_code == 200
        data = rv.get_json()
        assert data['success']


# ================ 性能测试 ================
class TestPerformance:
    """性能测试"""

    def test_search_performance(self):
        """搜索响应时间 < 500ms"""
        import time
        start = time.time()
        GlobalSearch.search('test')
        duration = time.time() - start
        assert duration < 0.5


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
