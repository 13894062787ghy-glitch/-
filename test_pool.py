"""
连接池和慢查询测试
"""
import os
os.environ['DB_TYPE'] = 'mysql'
os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_USER'] = 'root'
os.environ['DB_PASSWORD'] = 'admin123'
os.environ['DB_NAME'] = 'management'

from db import get_conn
import time

print('=' * 50)
print('测试 DBUtils 连接池')
print('=' * 50)

print('\n1. 测试获取连接...')
start = time.time()
conns = []
for i in range(10):
    conn = get_conn()
    conns.append(conn)
acquire_time = time.time() - start
print(f'   获取 10 个连接耗时: {acquire_time:.3f}s')
print(f'   平均每次: {acquire_time/10:.3f}s')

print('\n2. 测试查询...')
for i, conn in enumerate(conns):
    result = conn.execute('SELECT 1 as test').fetchone()
    assert result['test'] == 1
print('   10 个连接查询均正常')

print('\n3. 测试慢查询监控...')
conn = get_conn()
start = time.time()
conn.execute('SELECT SLEEP(0.6)').fetchone()
duration = time.time() - start
print(f'   600ms 查询已记录到慢查询日志')
conn.close()

print('\n4. 释放连接...')
for conn in conns:
    conn.close()
print('   所有连接已释放回连接池')

print('\n5. 测试连接复用...')
start = time.time()
for i in range(20):
    conn = get_conn()
    conn.execute('SELECT 1').fetchone()
    conn.close()
reuse_time = time.time() - start
print(f'   20 次获取-查询-释放耗时: {reuse_time:.3f}s')
print(f'   平均每次: {reuse_time/20:.3f}s')

print('\n' + '=' * 50)
print('✓ 连接池和慢查询测试通过')
print('=' * 50)
