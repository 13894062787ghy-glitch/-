# 用户体验优化子系统实施计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现 ECharts 数据仪表盘、Excel 导出、消息通知系统，提升用户体验

**Architecture:** 使用 ECharts 构建交互式图表，openpyxl 生成 Excel，Flask-SocketIO 实现实时通知

**Tech Stack:** ECharts、openpyxl、Flask-SocketIO

---

## 文件结构

| 文件 | 操作 | 说明 |
|------|------|------|
| `requirements.txt` | 修改 | 添加 Excel 和 WebSocket 依赖 |
| `static/dist/echarts-dashboard.js` | 创建 | ECharts 仪表盘 JS |
| `templates/dashboard_echarts.html` | 创建 | ECharts 仪表盘模板 |
| `export.py` | 创建 | Excel 导出模块 |
| `notification.py` | 创建 | 消息通知模块 |
| `app.py` | 修改 | 新增数据 API 和通知集成 |

---

## Task 1: 安装用户体验依赖

**Files:**
- Modify: `requirements.txt`

- [ ] **Step 1: 添加依赖到 requirements.txt**

```txt
# requirements.txt 在末尾添加

# 用户体验依赖
openpyxl==3.1.2
flask-socketio==5.3.6
```

- [ ] **Step 2: 安装依赖**

```bash
pip install openpyxl flask-socketio
```

- [ ] **Step 3: 提交依赖更新**

```bash
git add requirements.txt
git commit -m "feat: 添加用户体验优化依赖"
```

---

## Task 2: 创建 ECharts 数据仪表盘

**Files:**
- Create: `static/dist/echarts-dashboard.js`
- Create: `templates/dashboard_new.html`
- Modify: `app.py`

- [ ] **Step 1: 引入 ECharts**

在 layout.html 底部添加 ECharts CDN：

```html
<!-- templates/layout.html 在 body 末尾添加 -->
{% block extra_js %}{% endblock %}

<script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
```

- [ ] **Step 2: 创建仪表盘 JS**

```javascript
// static/dist/echarts-dashboard.js
/* ECharts 数据仪表盘 */

const DashboardCharts = {
  salaryTrend: null,
  deptSalary: null,
  attendanceStats: null,
  stockStatus: null,
  
  init() {
    this.salaryTrend = echarts.init(document.getElementById('chart-salary-trend'));
    this.deptSalary = echarts.init(document.getElementById('chart-dept-salary'));
    this.attendanceStats = echarts.init(document.getElementById('chart-attendance'));
    this.stockStatus = echarts.init(document.getElementById('chart-stock'));
    
    this.resize();
    window.addEventListener('resize', () => this.resize());
    
    this.loadData();
  },
  
  resize() {
    this.salaryTrend && this.salaryTrend.resize();
    this.deptSalary && this.deptSalary.resize();
    this.attendanceStats && this.attendanceStats.resize();
    this.stockStatus && this.stockStatus.resize();
  },
  
  async loadData() {
    try {
      const res = await fetch('/api/dashboard/stats');
      const data = await res.json();
      
      this.renderSalaryTrend(data.salary_trend);
      this.renderDeptSalary(data.dept_salary);
      this.renderAttendance(data.attendance);
      this.renderStock(data.stock);
    } catch (e) {
      console.error('加载仪表盘数据失败:', e);
    }
  },
  
  renderSalaryTrend(data) {
    const option = {
      title: { text: '工资趋势（近12个月）', left: 'center' },
      tooltip: { trigger: 'axis' },
      legend: { data: ['实发工资', '基本工资'], bottom: 0 },
      grid: { top: 60, left: 60, right: 20, bottom: 40 },
      xAxis: { type: 'category', data: data.months },
      yAxis: { type: 'value' },
      series: [
        {
          name: '实发工资',
          type: 'line',
          smooth: true,
          data: data.net_salary,
          areaStyle: { opacity: 0.3 },
          itemStyle: { color: '#8b5cf6' }
        },
        {
          name: '基本工资',
          type: 'line',
          smooth: true,
          data: data.base_salary,
          itemStyle: { color: '#06b6d4' }
        }
      ]
    };
    this.salaryTrend.setOption(option);
  },
  
  renderDeptSalary(data) {
    const option = {
      title: { text: '部门工资分布', left: 'center' },
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { type: 'scroll', bottom: 0 },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: true,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        data: data.map((item, i) => ({
          name: item.name,
          value: item.value,
          itemStyle: { color: this.getColor(i) }
        }))
      }]
    };
    this.deptSalary.setOption(option);
  },
  
  renderAttendance(data) {
    const option = {
      title: { text: '本月考勤统计', left: 'center' },
      tooltip: { trigger: 'axis' },
      grid: { top: 60, left: 60, right: 20, bottom: 40 },
      xAxis: { type: 'category', data: data.labels },
      yAxis: { type: 'value' },
      series: [{
        type: 'bar',
        data: data.values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#8b5cf6' },
            { offset: 1, color: '#ec4899' }
          ]),
          borderRadius: [4, 4, 0, 0]
        }
      }]
    };
    this.attendanceStats.setOption(option);
  },
  
  renderStock(data) {
    const option = {
      title: { text: '库存状态分布', left: 'center' },
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { type: 'scroll', bottom: 0 },
      series: [{
        type: 'pie',
        radius: '60%',
        data: data.map((item, i) => ({
          name: item.name,
          value: item.value,
          itemStyle: { color: this.getStatusColor(item.name) }
        }))
      }]
    };
    this.stockStatus.setOption(option);
  },
  
  getColor(index) {
    const colors = ['#8b5cf6', '#ec4899', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#6366f1', '#14b8a6'];
    return colors[index % colors.length];
  },
  
  getStatusColor(status) {
    const map = {
      '正常': '#10b981',
      '预警': '#f59e0b',
      '短缺': '#ef4444',
      '停用': '#9ca3af'
    };
    return map[status] || '#8b5cf6';
  },
  
  refresh() {
    this.loadData();
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('chart-salary-trend')) {
    DashboardCharts.init();
  }
});
```

- [ ] **Step 3: 创建新仪表盘模板**

```html
<!-- templates/dashboard_new.html -->
{% extends "layout.html" %}

{% block content %}
<div class="dashboard-container">
  <h1 class="dashboard-title">📊 数据仪表盘</h1>
  
  <div class="stats-cards">
    <div class="stat-card gradient-purple">
      <div class="stat-icon">💰</div>
      <div class="stat-info">
        <div class="stat-value">{{ stats.total_salary or 0 | format_currency }}</div>
        <div class="stat-label">工资总额</div>
      </div>
    </div>
    <div class="stat-card gradient-pink">
      <div class="stat-icon">👥</div>
      <div class="stat-info">
        <div class="stat-value">{{ stats.employee_count or 0 }}</div>
        <div class="stat-label">员工总数</div>
      </div>
    </div>
    <div class="stat-card gradient-cyan">
      <div class="stat-icon">✅</div>
      <div class="stat-info">
        <div class="stat-value">{{ stats.attendance_rate or 0 }}%</div>
        <div class="stat-label">出勤率</div>
      </div>
    </div>
    <div class="stat-card gradient-green">
      <div class="stat-icon">📋</div>
      <div class="stat-info">
        <div class="stat-value">{{ stats.pending_count or 0 }}</div>
        <div class="stat-label">待审批</div>
      </div>
    </div>
  </div>
  
  <div class="charts-grid">
    <div class="chart-card chart-wide">
      <div class="chart-header">
        <h3>工资趋势</h3>
        <button class="btn-refresh" onclick="DashboardCharts.refresh()">🔄 刷新</button>
      </div>
      <div id="chart-salary-trend" style="height: 350px;"></div>
    </div>
    
    <div class="chart-card">
      <div class="chart-header"><h3>部门工资分布</h3></div>
      <div id="chart-dept-salary" style="height: 350px;"></div>
    </div>
    
    <div class="chart-card">
      <div class="chart-header"><h3>考勤统计</h3></div>
      <div id="chart-attendance" style="height: 350px;"></div>
    </div>
    
    <div class="chart-card">
      <div class="chart-header"><h3>库存状态</h3></div>
      <div id="chart-stock" style="height: 350px;"></div>
    </div>
  </div>
</div>

<style>
.dashboard-container { padding: 20px; }
.dashboard-title { font-size: 28px; margin-bottom: 24px; }
.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}
.stat-card {
  border-radius: var(--radius);
  padding: 24px;
  color: white;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: var(--shadow-lg);
}
.gradient-purple { background: linear-gradient(135deg, #8b5cf6, #7c3aed); }
.gradient-pink { background: linear-gradient(135deg, #ec4899, #db2777); }
.gradient-cyan { background: linear-gradient(135deg, #06b6d4, #0891b2); }
.gradient-green { background: linear-gradient(135deg, #10b981, #059669); }
.stat-icon { font-size: 40px; }
.stat-value { font-size: 28px; font-weight: 700; }
.stat-label { opacity: 0.9; margin-top: 4px; }
.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}
.chart-card {
  background: white;
  border-radius: var(--radius);
  padding: 20px;
  box-shadow: var(--shadow-lg);
}
.chart-wide { grid-column: span 2; }
.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.chart-header h3 { margin: 0; font-size: 18px; }
.btn-refresh {
  padding: 8px 16px;
  border: none;
  border-radius: 8px;
  background: var(--gradient-primary);
  color: white;
  cursor: pointer;
}
@media (max-width: 768px) {
  .stats-cards { grid-template-columns: repeat(2, 1fr); }
  .charts-grid { grid-template-columns: 1fr; }
  .chart-wide { grid-column: span 1; }
}
</style>
{% endblock %}

{% block extra_js %}
<script src="{{ url_for('static', filename='dist/echarts-dashboard.js') }}"></script>
{% endblock %}
```

- [ ] **Step 4: 添加仪表盘 API**

```python
# app.py 添加仪表盘数据 API

@app.route('/api/dashboard/stats')
def api_dashboard_stats():
    """仪表盘数据 API"""
    conn = get_conn()
    
    # 工资趋势（近12个月）
    salary_trend_data = conn.execute('''
        SELECT salary_year, salary_month, 
               SUM(net_salary) as net_salary, 
               SUM(base_salary) as base_salary
        FROM salary_info
        GROUP BY salary_year, salary_month
        ORDER BY salary_year DESC, salary_month DESC
        LIMIT 12
    ''').fetchall()
    
    salary_trend = {
        'months': [],
        'net_salary': [],
        'base_salary': []
    }
    for row in reversed(salary_trend_data):
        salary_trend['months'].append(f"{row['salary_year']}-{row['salary_month']}")
        salary_trend['net_salary'].append(float(row['net_salary'] or 0))
        salary_trend['base_salary'].append(float(row['base_salary'] or 0))
    
    # 部门工资分布
    dept_data = conn.execute('''
        SELECT department_name, SUM(net_salary) as total
        FROM salary_info
        GROUP BY department_name
        ORDER BY total DESC
        LIMIT 10
    ''').fetchall()
    
    dept_salary = [{'name': r['department_name'] or '未知', 'value': float(r['total'] or 0)} 
                   for r in dept_data]
    
    # 考勤统计
    attendance_data = conn.execute('''
        SELECT status, COUNT(*) as count
        FROM attendance
        WHERE attendance_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        GROUP BY status
    ''').fetchall()
    
    attendance = {
        'labels': [r['status'] for r in attendance_data],
        'values': [r['count'] for r in attendance_data]
    }
    
    # 库存状态
    stock_data = conn.execute('''
        SELECT device_status, COUNT(*) as count
        FROM device_stock
        GROUP BY device_status
    ''').fetchall()
    
    stock = [{'name': r['device_status'] or '未知', 'value': r['count']} 
             for r in stock_data]
    
    conn.close()
    
    return jsonify({
        'salary_trend': salary_trend,
        'dept_salary': dept_salary,
        'attendance': attendance,
        'stock': stock
    })
```

- [ ] **Step 5: 提交 ECharts 仪表盘**

```bash
git add static/dist/echarts-dashboard.js templates/dashboard_new.html app.py
git commit -m "feat: 实现 ECharts 数据仪表盘"
```

---

## Task 3: 实现 Excel 导出功能

**Files:**
- Create: `export.py`
- Modify: `app.py`

- [ ] **Step 1: 创建 export.py**

```python
# export.py
"""
数据导出模块 - 支持 Excel 导出
"""
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from flask import send_file


def create_excel(headers, data, title='导出数据', sheet_name='Sheet1'):
    """
    创建 Excel 文件
    
    Args:
        headers: 表头列表 [('字段名', '显示名', width), ...]
        data: 数据列表（字典或列表）
        title: 标题
        sheet_name: 工作表名
    
    Returns:
        BytesIO: 文件对象
    """
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    
    # 样式定义
    header_font = Font(bold=True, size=11, color='FFFFFF')
    header_fill = PatternFill(start_color='8B5CF6', end_color='8B5CF6', fill_type='solid')
    header_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
    center_align = Alignment(horizontal='center', vertical='center')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # 写入标题行
    header_keys = []
    for col_idx, header in enumerate(headers, 1):
        key = header[0] if len(header) > 0 else ''
        display_name = header[1] if len(header) > 1 else key
        width = header[2] if len(header) > 2 else 15
        
        header_keys.append(key)
        
        cell = ws.cell(row=1, column=col_idx, value=display_name)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    
    # 写入数据
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, key in enumerate(header_keys, 1):
            if isinstance(row_data, dict):
                value = row_data.get(key, '')
            else:
                value = row_data[col_idx - 1] if col_idx - 1 < len(row_data) else ''
            
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = cell_align
            cell.border = thin_border
            
            # 数字类型居中
            if isinstance(value, (int, float)):
                cell.alignment = center_align
    
    # 冻结首行
    ws.freeze_panes = 'A2'
    
    # 自动筛选
    ws.auto_filter.ref = ws.dimensions
    
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return output


def export_excel_response(headers, data, filename='export.xlsx'):
    """导出 Excel 响应"""
    output = create_excel(headers, data, filename)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )


def export_salary_excel(salary_data):
    """导出工资信息 Excel"""
    headers = [
        ('id', 'ID', 8),
        ('personal_salary_no', '工号', 20),
        ('employee_name', '姓名', 12),
        ('department_name', '部门', 15),
        ('base_salary', '基本工资', 12),
        ('performance_salary', '绩效工资', 12),
        ('allowance', '补贴', 10),
        ('bonus', '奖金', 10),
        ('social_security', '社保扣除', 12),
        ('housing_fund', '公积金', 12),
        ('tax', '个税', 10),
        ('net_salary', '实发工资', 12),
        ('salary_year', '年', 6),
        ('salary_month', '月', 6),
    ]
    return export_excel_response(headers, salary_data, '工资信息.xlsx')


def export_employee_excel(employee_data):
    """导出员工信息 Excel"""
    headers = [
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
    return export_excel_response(headers, employee_data, '员工信息.xlsx')
```

- [ ] **Step 2: 在 app.py 添加导出路由**

```python
# app.py 添加导入
from export import export_salary_excel, export_employee_excel

# 修改工资导出路由
@app.route('/salary/export_excel')
def salary_export_excel():
    """工资信息 Excel 导出"""
    conn = get_conn()
    salary_list = conn.execute('SELECT * FROM salary_info ORDER BY salary_year DESC, salary_month DESC').fetchall()
    conn.close()
    return export_salary_excel(salary_list)

# 员工导出
@app.route('/employee/export_excel')
def employee_export_excel():
    """员工信息 Excel 导出"""
    conn = get_conn()
    emp_list = conn.execute('SELECT * FROM employees ORDER BY employee_no').fetchall()
    conn.close()
    return export_employee_excel(emp_list)
```

- [ ] **Step 3: 提交 Excel 导出功能**

```bash
git add export.py app.py
git commit -m "feat: 实现 Excel 导出功能"
```

---

## Task 4: 实现消息通知系统

**Files:**
- Create: `notification.py`
- Modify: `app.py`
- Modify: `templates/layout.html`

- [ ] **Step 1: 创建 notification.py**

```python
# notification.py
"""
消息通知模块
"""
import json
import os
from datetime import datetime
from flask import session
from flask_socketio import SocketIO, emit, join_room, leave_room

socketio = None


def init_notification(app):
    """初始化通知系统"""
    global socketio
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
    
    @socketio.on('connect')
    def handle_connect():
        user_id = session.get('user_id')
        if user_id:
            join_room(f'user_{user_id}')
    
    @socketio.on('disconnect')
    def handle_disconnect():
        user_id = session.get('user_id')
        if user_id:
            leave_room(f'user_{user_id}')
    
    return socketio


def send_notification(user_id, title, content, type='info', link=None):
    """
    发送实时通知给指定用户
    
    Args:
        user_id: 用户ID
        title: 通知标题
        content: 通知内容
        type: 类型 (info/success/warning/error)
        link: 跳转链接
    """
    if socketio is None:
        return
    
    notification = {
        'id': int(datetime.now().timestamp()),
        'title': title,
        'content': content,
        'type': type,
        'link': link,
        'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'read': False
    }
    
    # 保存到数据库
    save_notification(user_id, notification)
    
    # 实时推送
    emit('notification', notification, room=f'user_{user_id}')


def save_notification(user_id, notification):
    """保存通知到数据库"""
    from db import get_conn
    conn = get_conn()
    try:
        conn.execute(
            'INSERT INTO notifications (user_id, title, content, type, link, created_at) VALUES (?, ?, ?, ?, ?, ?)',
            (user_id, notification['title'], notification['content'], 
             notification['type'], notification.get('link'), 
             notification['time'])
        )
        conn.commit()
    except Exception:
        pass
    finally:
        conn.close()


def get_user_notifications(user_id, limit=20):
    """获取用户通知列表"""
    from db import get_conn
    conn = get_conn()
    notifications = conn.execute(
        'SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT ?',
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(n) for n in notifications]


def mark_notification_read(user_id, notification_id):
    """标记通知已读"""
    from db import get_conn
    conn = get_conn()
    try:
        conn.execute(
            'UPDATE notifications SET is_read = 1 WHERE user_id = ? AND id = ?',
            (user_id, notification_id)
        )
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def mark_all_read(user_id):
    """标记全部已读"""
    from db import get_conn
    conn = get_conn()
    try:
        conn.execute(
            'UPDATE notifications SET is_read = 1 WHERE user_id = ?',
            (user_id,)
        )
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def get_unread_count(user_id):
    """获取未读通知数量"""
    from db import get_conn
    conn = get_conn()
    result = conn.execute(
        'SELECT COUNT(*) as cnt FROM notifications WHERE user_id = ? AND is_read = 0',
        (user_id,)
    ).fetchone()
    conn.close()
    return result['cnt'] if result else 0
```

- [ ] **Step 2: 在 app.py 初始化通知系统**

```python
# app.py 添加导入和初始化

from notification import (
    init_notification, get_user_notifications, 
    mark_notification_read, mark_all_read, get_unread_count
)

# 在 app = Flask(__name__) 之后初始化
socketio = init_notification(app)

# 添加通知 API
@app.route('/api/notifications')
def api_notifications():
    """获取用户通知"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify([])
    notifications = get_user_notifications(user_id)
    return jsonify(notifications)


@app.route('/api/notifications/unread_count')
def api_unread_count():
    """获取未读数量"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'count': 0})
    return jsonify({'count': get_unread_count(user_id)})


@app.route('/api/notifications/<int:id>/read', methods=['POST'])
def api_mark_read(id):
    """标记已读"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False})
    mark_notification_read(user_id, id)
    return jsonify({'success': True})


@app.route('/api/notifications/read_all', methods=['POST'])
def api_read_all():
    """全部已读"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False})
    mark_all_read(user_id)
    return jsonify({'success': True})
```

- [ ] **Step 3: 修改 layout.html 添加通知中心**

```html
<!-- templates/layout.html 在顶栏添加通知按钮 -->

<div class="top-nav">
  ...
  <a href="#" class="notification-bell" onclick="toggleNotifications(event)">
    🔔
    <span class="badge" id="unread-badge" style="display:none;">0</span>
  </a>
  ...
</div>

<!-- 通知下拉面板 -->
<div class="notification-panel" id="notification-panel" style="display:none;">
  <div class="panel-header">
    <h4>通知中心</h4>
    <button onclick="markAllRead()" class="read-all-btn">全部已读</button>
  </div>
  <div class="notification-list" id="notification-list">
    <!-- 动态填充 -->
  </div>
</div>
```

- [ ] **Step 4: 添加通知 JS**

```javascript
// static/dist/notification.js
/* 通知系统前端 */

let socket;

function initNotifications() {
  if (typeof io !== 'undefined') {
    socket = io();
    
    socket.on('notification', function(data) {
      showNotificationToast(data);
      loadNotifications();
      updateUnreadBadge();
    });
  }
  
  loadNotifications();
  updateUnreadBadge();
  
  // 每30秒刷新未读数量
  setInterval(updateUnreadBadge, 30000);
}

async function loadNotifications() {
  try {
    const res = await fetch('/api/notifications');
    const data = await res.json();
    renderNotifications(data);
  } catch (e) {
    console.error('加载通知失败:', e);
  }
}

function renderNotifications(notifications) {
  const list = document.getElementById('notification-list');
  if (!list) return;
  
  if (!notifications.length) {
    list.innerHTML = '<div class="empty-state">暂无通知</div>';
    return;
  }
  
  list.innerHTML = notifications.map(n => `
    <div class="notification-item ${n.read ? 'read' : 'unread'}" 
         onclick="markAsRead(${n.id})">
      <div class="notif-type ${n.type}">●</div>
      <div class="notif-content">
        <div class="notif-title">${n.title}</div>
        <div class="notif-desc">${n.content}</div>
        <div class="notif-time">${n.time}</div>
      </div>
    </div>
  `).join('');
}

async function updateUnreadBadge() {
  try {
    const res = await fetch('/api/notifications/unread_count');
    const data = await res.json();
    const badge = document.getElementById('unread-badge');
    if (badge) {
      if (data.count > 0) {
        badge.style.display = 'inline-block';
        badge.textContent = data.count > 99 ? '99+' : data.count;
      } else {
        badge.style.display = 'none';
      }
    }
  } catch (e) {}
}

async function markAsRead(id) {
  await fetch(`/api/notifications/${id}/read`, { method: 'POST' });
  updateUnreadBadge();
  loadNotifications();
}

async function markAllRead() {
  await fetch('/api/notifications/read_all', { method: 'POST' });
  updateUnreadBadge();
  loadNotifications();
}

function showNotificationToast(notification) {
  // 显示桌面通知或 toast
  if (Notification && Notification.permission === 'granted') {
    new Notification(notification.title, {
      body: notification.content,
      icon: '📢'
    });
  }
}

function toggleNotifications(event) {
  event.stopPropagation();
  const panel = document.getElementById('notification-panel');
  if (panel) {
    panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
  }
}

document.addEventListener('click', () => {
  const panel = document.getElementById('notification-panel');
  if (panel) panel.style.display = 'none';
});

document.addEventListener('DOMContentLoaded', initNotifications);
```

- [ ] **Step 5: 提交通知系统**

```bash
git add notification.py static/dist/notification.js templates/layout.html app.py
git commit -m "feat: 实现消息通知系统（实时推送 + 通知中心）"
```

---

## Task 5: 测试验证用户体验优化

**Files:**
- Create: `tests/test_ux.py`

- [ ] **Step 1: 创建测试脚本**

```python
# tests/test_ux.py
"""
用户体验优化测试
"""
import os
os.environ['DB_TYPE'] = 'sqlite'

from export import create_excel, export_salary_excel
from io import BytesIO


def test_excel_export():
    """测试 Excel 导出"""
    print("测试 Excel 导出...")
    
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
    print("  ✓ Excel 导出测试通过")


if __name__ == '__main__':
    test_excel_export()
    print("\n✓ 用户体验优化测试通过")
```

- [ ] **Step 2: 运行测试**

```bash
python tests/test_ux.py
```

- [ ] **Step 3: 提交测试**

```bash
git add tests/test_ux.py
git commit -m "test: 添加用户体验优化测试"
```

---

## 实施完成检查

- [ ] ECharts 仪表盘正常显示（折线图、饼图、柱状图）
- [ ] 数据刷新功能正常
- [ ] Excel 导出功能正常（工资、员工导出）
- [ ] 实时通知推送正常（Socket.IO）
- [ ] 通知中心 UI 正常
- [ ] 未读数量角标正确

---

## 预期效果

| 功能 | 优化前 | 优化后 |
|------|--------|--------|
| 数据展示 | 纯表格/数字 | 交互式图表（折线图、饼图、柱状图） |
| 导出格式 | 仅 CSV | CSV + Excel（带样式、筛选、冻结） |
| 消息通知 | 无 | 实时推送 + 通知中心 + 未读角标 |
| 数据交互 | 静态页面 | 可点击、可筛选、可刷新 |