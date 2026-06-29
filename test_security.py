"""
安全加固测试脚本
验证密码哈希、文件验证、审计日志、频率限制等功能
"""
import os
import sys
import tempfile

os.environ.setdefault('DB_TYPE', 'sqlite')

print("=" * 60)
print("  智臻管理平台 - 安全加固验证测试")
print("=" * 60)

passed = 0
failed = 0


def test_case(name):
    def decorator(func):
        def wrapper():
            global passed, failed
            print(f"\n测试: {name}")
            try:
                func()
                print("  ✓ 通过")
                passed += 1
            except AssertionError as e:
                print(f"  ✗ 失败: {e}")
                failed += 1
            except Exception as e:
                print(f"  ✗ 异常: {e}")
                import traceback
                traceback.print_exc()
                failed += 1
        return wrapper
    return decorator


@test_case("Argon2 密码哈希")
def test_argon2_password():
    from security import (
        hash_password_argon2, verify_password_argon2,
        is_argon2_hash, hash_password, verify_password_compatible
    )

    password = "Test@123456"

    hashed = hash_password(password)
    print(f"  哈希值前缀: {hashed[:30]}...")

    assert is_argon2_hash(hashed), "应该是 Argon2 哈希格式"
    assert hashed.startswith('$argon2id'), "应该是 Argon2id"

    assert verify_password_compatible(hashed, password) is True, "正确密码应该验证通过"
    assert verify_password_compatible(hashed, "wrong_password") is False, "错误密码应该验证失败"


@test_case("旧密码兼容验证 (pbkdf2 -> Argon2 升级)")
def test_password_upgrade():
    from werkzeug.security import generate_password_hash
    from security import verify_password_compatible, is_argon2_hash

    old_password = "OldPass@123"
    old_hash = generate_password_hash(old_password)
    print(f"  旧哈希格式: pbkdf2")

    result = verify_password_compatible(old_hash, old_password)
    assert result == old_password, "验证成功时应该返回原密码以便升级"

    assert verify_password_compatible(old_hash, "wrong") is False, "错误密码应该失败"


@test_case("文件扩展名验证")
def test_file_extension_validation():
    from file_validator import FileValidator, DANGEROUS_EXTENSIONS

    validator = FileValidator(['image', 'document'])

    assert validator.validate_extension('photo.jpg') == 'jpg'
    assert validator.validate_extension('report.pdf') == 'pdf'
    assert validator.validate_extension('data.csv') == 'csv'

    for ext in DANGEROUS_EXTENSIONS[:5]:
        try:
            validator.validate_extension(f'malware.{ext}')
            assert False, f"应该拒绝 {ext} 文件"
        except Exception:
            pass

    try:
        validator.validate_extension('script.py')
        assert False, "应该拒绝 py 文件"
    except Exception:
        pass

    print(f"  危险扩展名数量: {len(DANGEROUS_EXTENSIONS)}")


@test_case("文件 MIME 类型检测")
def test_mime_detection():
    from file_validator import _detect_mime_from_header

    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as f:
        f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF')
        temp_path = f.name

    try:
        mime = _detect_mime_from_header(temp_path)
        print(f"  检测到的 MIME: {mime}")
        assert mime == 'image/jpeg', "应该检测为 JPEG"
    finally:
        os.unlink(temp_path)


@test_case("审计日志 - 操作日志")
def test_audit_operation_log():
    from audit import AuditLog

    AuditLog.operation(
        user_id=1,
        username='admin',
        action='create',
        resource_type='salary',
        resource_id=100,
        ip='127.0.0.1',
        details={'amount': 5000}
    )

    log_file = os.path.join(os.path.dirname(__file__), 'logs', 'audit_operation.log')
    assert os.path.exists(log_file), "操作日志文件应该存在"
    print(f"  日志文件: {log_file}")


@test_case("审计日志 - 安全事件")
def test_audit_security_log():
    from audit import AuditLog

    AuditLog.security(
        event_type='login_failed',
        ip='192.168.1.100',
        username='test_user',
        details={'reason': '密码错误'}
    )

    AuditLog.brute_force_detected(
        ip='10.0.0.1',
        username='admin',
        attempts=10
    )

    log_file = os.path.join(os.path.dirname(__file__), 'logs', 'audit_security.log')
    assert os.path.exists(log_file), "安全日志文件应该存在"
    print(f"  日志文件: {log_file}")


@test_case("IP 黑名单管理")
def test_ip_blacklist():
    from app import is_ip_blacklisted, add_ip_to_blacklist, remove_ip_from_blacklist

    test_ip = '192.168.99.99'

    assert not is_ip_blacklisted(test_ip), "初始状态应该不在黑名单"

    add_ip_to_blacklist(test_ip, "测试封禁", duration=60)
    assert is_ip_blacklisted(test_ip), "添加后应该在黑名单"

    remove_ip_from_blacklist(test_ip)
    assert not is_ip_blacklisted(test_ip), "移除后应该不在黑名单"

    print(f"  测试 IP: {test_ip}")


@test_case("密码强度检查")
def test_password_strength():
    from security import check_password_strength

    weak_pw = '123'
    ok, msg = check_password_strength(weak_pw)
    assert not ok, "短密码应该不通过"
    print(f"  弱密码: {msg}")

    strong_pw = 'Strong@Pass123'
    ok, msg = check_password_strength(strong_pw)
    assert ok, "强密码应该通过"
    print(f"  强密码: {msg}")


@test_case("Flask-Limiter 集成")
def test_limiter():
    from app import app, limiter, HAS_LIMITER

    if HAS_LIMITER:
        assert limiter is not None, "频率限制器应该已初始化"
        print(f"  Limiter 已启用: {type(limiter).__name__}")
    else:
        print("  Limiter 未安装（跳过）")


@test_case("App 启动完整性")
def test_app_startup():
    from app import app

    assert app is not None, "App 应该已创建"
    assert app.config['SECRET_KEY'] is not None, "SECRET_KEY 应该已配置"
    assert not app.config['DEBUG'], "生产环境 DEBUG 应该关闭"
    assert app.config['SESSION_TIMEOUT'] == 1800, "会话超时应该为 1800 秒"

    rules = [rule.rule for rule in app.url_map._rules]
    print(f"  路由数量: {len(rules)}")
    assert len(rules) > 100, "应该有足够的路由"


def main():
    test_argon2_password()
    test_password_upgrade()
    test_file_extension_validation()
    test_mime_detection()
    test_audit_operation_log()
    test_audit_security_log()
    test_ip_blacklist()
    test_password_strength()
    test_limiter()
    test_app_startup()

    print("\n" + "=" * 60)
    print(f"  测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)

    if failed == 0:
        print("\n🎉 所有安全加固测试通过！")
        return 0
    else:
        print(f"\n⚠️  有 {failed} 项测试失败")
        return 1


if __name__ == '__main__':
    sys.exit(main())
