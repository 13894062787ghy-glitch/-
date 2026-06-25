import os

BASE_DIR = os.path.dirname(__file__)
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')

def make_list_template(module_name, module_title, icon, fields, add_route, detail_route=None):
    field_headers = ''.join([f'<th>{f}</th>' for f in fields])
    
    return f'''{{% extends "layout.html" %}}
{{% block title %}}{module_title} - 智臻管理平台{{% endblock %}}
{{% block content %}}
<div class="page-header">
    <h1><span class="page-icon">{icon}</span> {module_title}</h1>
    <div class="page-actions">
        <a href="{{{{ url_for('{add_route}') }}}}" class="btn btn-primary">+ 添加</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索..." value="{{{{ keyword|default('') }}}}">
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>
            
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            {field_headers}
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {{% for item in items %}}
                        <tr>
                            {''.join([f'<td>{{{{ item["{f.lower().replace(" ", "_")}"]|default("-") }}}}</td>' for f in fields])}
                            <td>
                                <a href="{{{{ url_for('{detail_route or add_route}_edit', id=item['id']) }}}}" class="btn-link">编辑</a>
                                <a href="{{{{ url_for('{detail_route or add_route}_delete', id=item['id']) }}}}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {{% else %}}
                        <tr><td colspan="{len(fields) + 1}" class="text-center text-muted">暂无数据</td></tr>
                        {{% endfor %}}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{{% endblock %}}
'''

def make_form_template(module_name, module_title, icon, fields, submit_route, edit_route=None):
    form_fields = ''
    for field_name, field_type in fields:
        if field_type == 'textarea':
            form_fields += f'''
                <div class="form-group">
                    <label class="form-label">{field_name}</label>
                    <textarea class="form-control" name="{field_name.lower().replace(' ', '_')}" rows="3">{{{{ item["{field_name.lower().replace(' ', '_')}"]|default('') }}}}</textarea>
                </div>'''
        elif field_type == 'number':
            form_fields += f'''
                <div class="form-group">
                    <label class="form-label">{field_name}</label>
                    <input type="number" class="form-control" name="{field_name.lower().replace(' ', '_')}" value="{{{{ item["{field_name.lower().replace(' ', '_')}"]|default('') }}}}">
                </div>'''
        elif field_type == 'date':
            form_fields += f'''
                <div class="form-group">
                    <label class="form-label">{field_name}</label>
                    <input type="date" class="form-control" name="{field_name.lower().replace(' ', '_')}" value="{{{{ item["{field_name.lower().replace(' ', '_')}"]|default('') }}}}">
                </div>'''
        elif field_type == 'select':
            form_fields += f'''
                <div class="form-group">
                    <label class="form-label">{field_name}</label>
                    <select class="form-control" name="{field_name.lower().replace(' ', '_')}">
                        <option value="">请选择</option>
                    </select>
                </div>'''
        else:
            form_fields += f'''
                <div class="form-group">
                    <label class="form-label">{field_name}</label>
                    <input type="text" class="form-control" name="{field_name.lower().replace(' ', '_')}" value="{{{{ item["{field_name.lower().replace(' ', '_')}"]|default('') }}}}">
                </div>'''
    
    return f'''{{% extends "layout.html" %}}
{{% block title %}}{'编辑' if edit_route else '添加'}{module_title} - 智臻管理平台{{% endblock %}}
{{% block content %}}
<div class="page-header">
    <h1><span class="page-icon">{icon}</span> {'编辑' if edit_route else '添加'}{module_title}</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 600px;">
                {form_fields}
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="javascript:history.back()" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{{% endblock %}}
'''

# 1. 审批中心
os.makedirs(os.path.join(TEMPLATES_DIR, 'approval'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'approval', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}审批中心 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">✅</span> 审批中心</h1>
</div>

<div class="page-body">
    <div class="stats-row">
        <div class="stat-card stat-pending">
            <div class="stat-value">{{ pending_count }}</div>
            <div class="stat-label">待审批</div>
        </div>
    </div>

    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索审批单..." value="{{ keyword }}">
                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}">全部状态</option>
                    <option value="待审批" {% if status == '待审批' %}selected{% endif %}">待审批</option>
                    <option value="已通过" {% if status == '已通过' %}selected{% endif %}">已通过</option>
                    <option value="已拒绝" {% if status == '已拒绝' %}selected{% endif %}">已拒绝</option>
                </select>
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>审批编号</th>
                            <th>类型</th>
                            <th>标题</th>
                            <th>申请人</th>
                            <th>状态</th>
                            <th>申请时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['approval_no'] }}</td>
                            <td><span class="badge badge-info">{{ item['approval_type'] }}</span></td>
                            <td>{{ item['title'] }}</td>
                            <td>{{ item['applicant_name'] }}</td>
                            <td>
                                {% if item['status'] == '待审批' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% elif item['status'] == '已通过' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-danger">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['created_at'] }}</td>
                            <td>
                                <a href="{{ url_for('approval_detail', id=item['id']) }}" class="btn-link">查看</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" class="text-center text-muted">暂无审批记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'approval', 'detail.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}审批详情 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">✅</span> 审批详情</h1>
    <div class="page-actions">
        <a href="javascript:history.back()" class="btn btn-secondary">返回</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="detail-view">
                <div class="detail-row">
                    <span class="detail-label">审批编号</span>
                    <span class="detail-value">{{ item['approval_no'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">审批类型</span>
                    <span class="detail-value">{{ item['approval_type'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">标题</span>
                    <span class="detail-value">{{ item['title'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">申请人</span>
                    <span class="detail-value">{{ item['applicant_name'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">申请内容</span>
                    <span class="detail-value">{{ item['content'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">状态</span>
                    <span class="detail-value">
                        {% if item['status'] == '待审批' %}
                        <span class="badge badge-warning">{{ item['status'] }}</span>
                        {% elif item['status'] == '已通过' %}
                        <span class="badge badge-success">{{ item['status'] }}</span>
                        {% else %}
                        <span class="badge badge-danger">{{ item['status'] }}</span>
                        {% endif %}
                    </span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">申请时间</span>
                    <span class="detail-value">{{ item['created_at'] }}</span>
                </div>
            </div>

            {% if is_admin and item['status'] == '待审批' %}
            <div class="form-group" style="margin-top: 30px;">
                <form method="POST" action="{{ url_for('approval_approve', id=item['id']) }}" style="display: inline;">
                    <button type="submit" class="btn btn-success">通过</button>
                </form>
                <form method="POST" action="{{ url_for('approval_reject', id=item['id']) }}" style="display: inline;">
                    <button type="submit" class="btn btn-danger">拒绝</button>
                </form>
            </div>
            {% endif %}
        </div>
    </div>
</div>
{% endblock %}
''')

# 2. 部门管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'department'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'department', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}部门管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🏢</span> 部门管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('department_add') }}" class="btn btn-primary">+ 添加部门</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索部门..." value="{{ keyword }}">
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>部门编号</th>
                            <th>部门名称</th>
                            <th>部门负责人</th>
                            <th>联系电话</th>
                            <th>排序</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['dept_no'] }}</td>
                            <td>{{ item['dept_name'] }}</td>
                            <td>{{ item['dept_head']|default('-') }}</td>
                            <td>{{ item['phone']|default('-') }}</td>
                            <td>{{ item['sort_order'] }}</td>
                            <td>
                                {% if item['status'] == '在职' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>
                                <a href="{{ url_for('department_edit', id=item['id']) }}" class="btn-link">编辑</a>
                                <a href="{{ url_for('department_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" class="text-center text-muted">暂无部门数据</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'department', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}{{ '编辑' if item else '添加' }}部门 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🏢</span> {{ '编辑' if item else '添加' }}部门</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">部门名称 *</label>
                    <input type="text" class="form-control" name="dept_name" value="{{ item['dept_name']|default('') }}" required>
                </div>
                <div class="form-group">
                    <label class="form-label">上级部门</label>
                    <select class="form-control" name="parent_id">
                        <option value="0">无</option>
                        {% for d in depts %}
                        <option value="{{ d['id'] }}" {% if item and item['parent_id'] == d['id'] %}selected{% endif %}>{{ d['dept_name'] }}</option>
                        {% endfor %}
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">部门负责人</label>
                    <input type="text" class="form-control" name="dept_head" value="{{ item['dept_head']|default('') }}">
                </div>
                <div class="form-group">
                    <label class="form-label">联系电话</label>
                    <input type="text" class="form-control" name="phone" value="{{ item['phone']|default('') }}">
                </div>
                <div class="form-group">
                    <label class="form-label">排序</label>
                    <input type="number" class="form-control" name="sort_order" value="{{ item['sort_order']|default(0) }}">
                </div>
                {% if item %}
                <div class="form-group">
                    <label class="form-label">状态</label>
                    <select class="form-control" name="status">
                        <option value="在职" {% if item['status'] == '在职' %}selected{% endif %}">在职</option>
                        <option value="停用" {% if item['status'] == '停用' %}selected{% endif %}">停用</option>
                    </select>
                </div>
                {% endif %}
                <div class="form-group">
                    <label class="form-label">描述</label>
                    <textarea class="form-control" name="description" rows="3">{{ item['description']|default('') }}</textarea>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('department_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 3. 角色管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'role'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'role', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}角色管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">👑</span> 角色权限管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('role_add') }}" class="btn btn-primary">+ 添加角色</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>角色名称</th>
                            <th>角色编码</th>
                            <th>描述</th>
                            <th>状态</th>
                            <th>创建时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['role_name'] }}</td>
                            <td><code>{{ item['role_code'] }}</code></td>
                            <td>{{ item['description']|default('-') }}</td>
                            <td>
                                {% if item['status'] == '启用' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['created_at'] }}</td>
                            <td>
                                <a href="{{ url_for('role_edit', id=item['id']) }}" class="btn-link">编辑</a>
                                <a href="{{ url_for('role_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="6" class="text-center text-muted">暂无角色数据</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'role', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}{{ '编辑' if item else '添加' }}角色 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">👑</span> {{ '编辑' if item else '添加' }}角色</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">角色名称 *</label>
                    <input type="text" class="form-control" name="role_name" value="{{ item['role_name']|default('') }}" required>
                </div>
                <div class="form-group">
                    <label class="form-label">角色编码 *</label>
                    <input type="text" class="form-control" name="role_code" value="{{ item['role_code']|default('') }}" required>
                </div>
                <div class="form-group">
                    <label class="form-label">角色描述</label>
                    <textarea class="form-control" name="description" rows="3">{{ item['description']|default('') }}</textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">权限配置</label>
                    <textarea class="form-control" name="permissions" rows="4" placeholder="权限列表，逗号分隔">{{ item['permissions']|default('') }}</textarea>
                </div>
                {% if item %}
                <div class="form-group">
                    <label class="form-label">状态</label>
                    <select class="form-control" name="status">
                        <option value="启用" {% if item['status'] == '启用' %}selected{% endif %}">启用</option>
                        <option value="停用" {% if item['status'] == '停用' %}selected{% endif %}">停用</option>
                    </select>
                </div>
                {% endif %}
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('role_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 4. 工作日志
os.makedirs(os.path.join(TEMPLATES_DIR, 'worklog'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'worklog', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}工作日志 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📝</span> 工作日志管理</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索日志..." value="{{ keyword }}">
                <select name="type">
                    <option value="all" {% if log_type == 'all' %}selected{% endif %}">全部类型</option>
                    <option value="日报" {% if log_type == '日报' %}selected{% endif %}">日报</option>
                    <option value="周报" {% if log_type == '周报' %}selected{% endif %}">周报</option>
                    <option value="月报" {% if log_type == '月报' %}selected{% endif %}">月报</option>
                </select>
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>类型</th>
                            <th>员工</th>
                            <th>部门</th>
                            <th>日期</th>
                            <th>工作内容</th>
                            <th>提交时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td><span class="badge badge-info">{{ item['log_type'] }}</span></td>
                            <td>{{ item['employee_name'] }}</td>
                            <td>{{ item['department']|default('-') }}</td>
                            <td>{{ item['log_date'] }}</td>
                            <td style="max-width: 300px;">{{ item['content'][:50] }}...</td>
                            <td>{{ item['created_at'] }}</td>
                            <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" class="text-center text-muted">暂无日志记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 5. 会议管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'meeting'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'meeting', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}会议管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📅</span> 会议管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('meeting_add') }}" class="btn btn-primary">+ 添加会议</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索会议..." value="{{ keyword }}">
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>会议编号</th>
                            <th>会议主题</th>
                            <th>会议室</th>
                            <th>日期</th>
                            <th>时间</th>
                            <th>组织者</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['meeting_no'] }}</td>
                            <td>{{ item['title'] }}</td>
                            <td>{{ item['room']|default('-') }}</td>
                            <td>{{ item['meeting_date'] }}</td>
                            <td>{{ item['start_time'] }} - {{ item['end_time'] }}</td>
                            <td>{{ item['organizer']|default('-') }}</td>
                            <td>
                                {% if item['status'] == '未开始' %}
                                <span class="badge badge-info">{{ item['status'] }}</span>
                                {% elif item['status'] == '进行中' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>
                                <a href="{{ url_for('meeting_edit', id=item['id']) }}" class="btn-link">编辑</a>
                                <a href="{{ url_for('meeting_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="8" class="text-center text-muted">暂无会议记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'meeting', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}{{ '编辑' if item else '添加' }}会议 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📅</span> {{ '编辑' if item else '添加' }}会议</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 600px;">
                <div class="form-group">
                    <label class="form-label">会议主题 *</label>
                    <input type="text" class="form-control" name="title" value="{{ item['title']|default('') }}" required>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">会议室</label>
                            <input type="text" class="form-control" name="room" value="{{ item['room']|default('') }}">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">组织者</label>
                            <input type="text" class="form-control" name="organizer" value="{{ item['organizer']|default('') }}">
                        </div>
                    </div>
                </div>
                <div class="row">
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">会议日期</label>
                            <input type="date" class="form-control" name="meeting_date" value="{{ item['meeting_date']|default('') }}">
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">开始时间</label>
                            <input type="time" class="form-control" name="start_time" value="{{ item['start_time']|default('') }}">
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">结束时间</label>
                            <input type="time" class="form-control" name="end_time" value="{{ item['end_time']|default('') }}">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">参会人员</label>
                    <input type="text" class="form-control" name="participants" value="{{ item['participants']|default('') }}" placeholder="多个人员用逗号分隔">
                </div>
                <div class="form-group">
                    <label class="form-label">会议内容</label>
                    <textarea class="form-control" name="content" rows="4">{{ item['content']|default('') }}</textarea>
                </div>
                {% if item %}
                <div class="form-group">
                    <label class="form-label">会议纪要</label>
                    <textarea class="form-control" name="minutes" rows="4">{{ item['minutes']|default('') }}</textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">状态</label>
                    <select class="form-control" name="status">
                        <option value="未开始" {% if item['status'] == '未开始' %}selected{% endif %}">未开始</option>
                        <option value="进行中" {% if item['status'] == '进行中' %}selected{% endif %}">进行中</option>
                        <option value="已结束" {% if item['status'] == '已结束' %}selected{% endif %}">已结束</option>
                    </select>
                </div>
                {% endif %}
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('meeting_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 6. 项目管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'project'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'project', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}项目管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🚀</span> 项目管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('project_add') }}" class="btn btn-primary">+ 新建项目</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索项目..." value="{{ keyword }}">
                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}">全部状态</option>
                    <option value="进行中" {% if status == '进行中' %}selected{% endif %}">进行中</option>
                    <option value="已完成" {% if status == '已完成' %}selected{% endif %}">已完成</option>
                    <option value="已暂停" {% if status == '已暂停' %}selected{% endif %}">已暂停</option>
                </select>
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>项目编号</th>
                            <th>项目名称</th>
                            <th>类型</th>
                            <th>负责人</th>
                            <th>进度</th>
                            <th>起止日期</th>
                            <th>预算</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['project_no'] }}</td>
                            <td>{{ item['project_name'] }}</td>
                            <td>{{ item['project_type']|default('-') }}</td>
                            <td>{{ item['manager']|default('-') }}</td>
                            <td>
                                <div class="progress">
                                    <div class="progress-bar" style="width: {{ item['progress'] }}%"></div>
                                </div>
                                <small>{{ item['progress'] }}%</small>
                            </td>
                            <td>{{ item['start_date'] }} ~ {{ item['end_date'] }}</td>
                            <td>¥{{ item['budget'] }}</td>
                            <td>
                                {% if item['status'] == '进行中' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% elif item['status'] == '已完成' %}
                                <span class="badge badge-primary">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>
                                <a href="{{ url_for('project_detail', id=item['id']) }}" class="btn-link">详情</a>
                                <a href="{{ url_for('project_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="9" class="text-center text-muted">暂无项目</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'project', 'detail.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}{{ project['project_name'] }} - 项目详情{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🚀</span> {{ project['project_name'] }}</h1>
    <div class="page-actions">
        <a href="{{ url_for('project_list') }}" class="btn btn-secondary">返回列表</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="detail-view">
                <div class="detail-row">
                    <span class="detail-label">项目编号</span>
                    <span class="detail-value">{{ project['project_no'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">项目类型</span>
                    <span class="detail-value">{{ project['project_type']|default('-') }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">负责人</span>
                    <span class="detail-value">{{ project['manager']|default('-') }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">项目成员</span>
                    <span class="detail-value">{{ project['members']|default('-') }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">起止日期</span>
                    <span class="detail-value">{{ project['start_date'] }} ~ {{ project['end_date'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">项目预算</span>
                    <span class="detail-value">¥{{ project['budget'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">状态</span>
                    <span class="detail-value">{{ project['status'] }}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">描述</span>
                    <span class="detail-value">{{ project['description']|default('-') }}</span>
                </div>
            </div>
        </div>
    </div>

    <div class="card">
        <div class="card-header">
            <h3>任务列表</h3>
            <button class="btn btn-sm btn-primary" onclick="document.getElementById('add-task-form').style.display='block'">+ 添加任务</button>
        </div>
        <div class="card-body">
            <div id="add-task-form" style="display: none; margin-bottom: 20px; padding: 15px; background: #f8f9fa; border-radius: 8px;">
                <form method="POST" action="{{ url_for('project_task_add', id=project['id']) }}">
                    <div class="row">
                        <div class="col-md-3">
                            <input type="text" class="form-control" name="task_name" placeholder="任务名称" required>
                        </div>
                        <div class="col-md-2">
                            <input type="text" class="form-control" name="assignee" placeholder="负责人">
                        </div>
                        <div class="col-md-2">
                            <select class="form-control" name="priority">
                                <option value="高">高优先级</option>
                                <option value="中" selected>中优先级</option>
                                <option value="低">低优先级</option>
                            </select>
                        </div>
                        <div class="col-md-2">
                            <input type="date" class="form-control" name="due_date">
                        </div>
                        <div class="col-md-2">
                            <button type="submit" class="btn btn-primary">添加</button>
                        </div>
                    </div>
                </form>
            </div>

            <table class="table">
                <thead>
                    <tr>
                        <th>任务名称</th>
                        <th>负责人</th>
                        <th>优先级</th>
                        <th>截止日期</th>
                        <th>进度</th>
                        <th>状态</th>
                    </tr>
                </thead>
                <tbody>
                    {% for task in tasks %}
                    <tr>
                        <td>{{ task['task_name'] }}</td>
                        <td>{{ task['assignee']|default('-') }}</td>
                        <td>
                            {% if task['priority'] == '高' %}
                            <span class="badge badge-danger">{{ task['priority'] }}</span>
                            {% elif task['priority'] == '中' %}
                            <span class="badge badge-warning">{{ task['priority'] }}</span>
                            {% else %}
                            <span class="badge badge-info">{{ task['priority'] }}</span>
                            {% endif %}
                        </td>
                        <td>{{ task['due_date']|default('-') }}</td>
                        <td>
                            <div class="progress" style="width: 100px;">
                                <div class="progress-bar" style="width: {{ task['progress'] }}%"></div>
                            </div>
                        </td>
                        <td><span class="badge badge-info">{{ task['status'] }}</span></td>
                    </tr>
                    {% else %}
                    <tr><td colspan="6" class="text-center text-muted">暂无任务</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'project', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}{{ '编辑' if item else '新建' }}项目 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🚀</span> {{ '编辑' if item else '新建' }}项目</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 600px;">
                <div class="form-group">
                    <label class="form-label">项目名称 *</label>
                    <input type="text" class="form-control" name="project_name" value="{{ item['project_name']|default('') }}" required>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">项目类型</label>
                            <input type="text" class="form-control" name="project_type" value="{{ item['project_type']|default('') }}">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">负责人</label>
                            <input type="text" class="form-control" name="manager" value="{{ item['manager']|default('') }}">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">项目成员</label>
                    <input type="text" class="form-control" name="members" value="{{ item['members']|default('') }}" placeholder="多个成员用逗号分隔">
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">开始日期</label>
                            <input type="date" class="form-control" name="start_date" value="{{ item['start_date']|default('') }}">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">结束日期</label>
                            <input type="date" class="form-control" name="end_date" value="{{ item['end_date']|default('') }}">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">项目预算</label>
                    <input type="number" class="form-control" name="budget" value="{{ item['budget']|default(0) }}">
                </div>
                <div class="form-group">
                    <label class="form-label">项目描述</label>
                    <textarea class="form-control" name="description" rows="4">{{ item['description']|default('') }}</textarea>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('project_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 7. 消息通知
os.makedirs(os.path.join(TEMPLATES_DIR, 'notification'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'notification', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}消息通知 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🔔</span> 消息通知
        {% if unread_count > 0 %}
        <span class="badge badge-danger" style="font-size: 14px;">{{ unread_count }} 条未读</span>
        {% endif %}
    </h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="notification-list">
                {% for item in items %}
                <a href="{{ url_for('notification_read', id=item['id']) }}" class="notification-item {% if item['is_read'] == 0 %}unread{% endif %}">
                    <div class="notification-icon">
                        {% if item['type'] == '系统' %}
                        <span class="badge badge-primary">系统</span>
                        {% elif item['type'] == '审批' %}
                        <span class="badge badge-warning">审批</span>
                        {% else %}
                        <span class="badge badge-info">通知</span>
                        {% endif %}
                    </div>
                    <div class="notification-content">
                        <div class="notification-title">{{ item['title'] }}</div>
                        <div class="notification-desc">{{ item['content']|default('')[:50] }}</div>
                        <div class="notification-time">{{ item['created_at'] }}</div>
                    </div>
                    {% if item['is_read'] == 0 %}
                    <div class="notification-dot"></div>
                    {% endif %}
                </a>
                {% else %}
                <div class="text-center text-muted py-5">暂无消息</div>
                {% endfor %}
            </div>
        </div>
    </div>
</div>
<style>
.notification-list { display: flex; flex-direction: column; gap: 8px; }
.notification-item { display: flex; align-items: center; gap: 15px; padding: 15px; border-radius: 8px; text-decoration: none; color: inherit; transition: background 0.2s; }
.notification-item:hover { background: #f8f9fa; }
.notification-item.unread { background: #eff6ff; }
.notification-icon { flex-shrink: 0; }
.notification-content { flex: 1; min-width: 0; }
.notification-title { font-weight: 500; margin-bottom: 4px; }
.notification-desc { font-size: 13px; color: #6c757d; }
.notification-time { font-size: 12px; color: #adb5bd; margin-top: 4px; }
.notification-dot { width: 10px; height: 10px; background: #ef4444; border-radius: 50%; flex-shrink: 0; }
</style>
{% endblock %}
''')

# 8. 文档中心
os.makedirs(os.path.join(TEMPLATES_DIR, 'document'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'document', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}文档中心 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📁</span> 文档中心</h1>
    <div class="page-actions">
        <a href="{{ url_for('document_add') }}" class="btn btn-primary">+ 上传文档</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索文档..." value="{{ keyword }}">
                <select name="category">
                    <option value="all" {% if category == 'all' %}selected{% endif %}">全部分类</option>
                    <option value="制度规范" {% if category == '制度规范' %}selected{% endif %}">制度规范</option>
                    <option value="培训资料" {% if category == '培训资料' %}selected{% endif %}">培训资料</option>
                    <option value="合同模板" {% if category == '合同模板' %}selected{% endif %}">合同模板</option>
                    <option value="其他" {% if category == '其他' %}selected{% endif %}">其他</option>
                </select>
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>文档编号</th>
                            <th>标题</th>
                            <th>分类</th>
                            <th>作者</th>
                            <th>下载量</th>
                            <th>权限</th>
                            <th>上传时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['doc_no'] }}</td>
                            <td>{{ item['title'] }}</td>
                            <td><span class="badge badge-info">{{ item['category']|default('-') }}</span></td>
                            <td>{{ item['author']|default('-') }}</td>
                            <td>{{ item['downloads'] }}</td>
                            <td><span class="badge badge-secondary">{{ item['permission'] }}</span></td>
                            <td>{{ item['created_at'] }}</td>
                            <td>
                                <a href="#" class="btn-link">下载</a>
                                <a href="{{ url_for('document_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="8" class="text-center text-muted">暂无文档</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'document', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}上传文档 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📁</span> 上传文档</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">文档标题 *</label>
                    <input type="text" class="form-control" name="title" value="{{ item['title']|default('') }}" required>
                </div>
                <div class="form-group">
                    <label class="form-label">分类</label>
                    <select class="form-control" name="category">
                        <option value="制度规范">制度规范</option>
                        <option value="培训资料">培训资料</option>
                        <option value="合同模板">合同模板</option>
                        <option value="其他">其他</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">作者</label>
                    <input type="text" class="form-control" name="author" value="{{ item['author']|default('') }}">
                </div>
                <div class="form-group">
                    <label class="form-label">可见权限</label>
                    <select class="form-control" name="permission">
                        <option value="全员可见">全员可见</option>
                        <option value="仅管理员">仅管理员</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">描述</label>
                    <textarea class="form-control" name="description" rows="3">{{ item['description']|default('') }}</textarea>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('document_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 9. 意见反馈
os.makedirs(os.path.join(TEMPLATES_DIR, 'feedback'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'feedback', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}意见反馈 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">💬</span> 意见反馈管理</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}">全部状态</option>
                    <option value="待处理" {% if status == '待处理' %}selected{% endif %}">待处理</option>
                    <option value="处理中" {% if status == '处理中' %}selected{% endif %}">处理中</option>
                    <option value="已处理" {% if status == '已处理' %}selected{% endif %}">已处理</option>
                </select>
                <button type="submit" class="btn btn-primary">筛选</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>反馈编号</th>
                            <th>类型</th>
                            <th>标题</th>
                            <th>反馈人</th>
                            <th>状态</th>
                            <th>提交时间</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['feedback_no'] }}</td>
                            <td><span class="badge badge-info">{{ item['type']|default('-') }}</span></td>
                            <td>{{ item['title'] }}</td>
                            <td>{{ item['employee_name'] or '匿名' }}</td>
                            <td>
                                {% if item['status'] == '待处理' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% elif item['status'] == '处理中' %}
                                <span class="badge badge-info">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['created_at'] }}</td>
                            <td>
                                <button class="btn-link" onclick="showReply({{ item['id'] }})">回复</button>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" class="text-center text-muted">暂无反馈</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
<script>
function showReply(id) {
    const reply = prompt("请输入回复内容：");
    if (reply) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = '/feedbacks/' + id + '/reply';
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = 'reply';
        input.value = reply;
        form.appendChild(input);
        document.body.appendChild(form);
        form.submit();
    }
}
</script>
{% endblock %}
''')

# 10. 奖惩管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'rp'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'rp', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}奖惩管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🏆</span> 奖惩管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('rp_add') }}" class="btn btn-primary">+ 添加记录</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索员工..." value="{{ keyword }}">
                <select name="type">
                    <option value="all" {% if rp_type == 'all' %}selected{% endif %}">全部类型</option>
                    <option value="奖励" {% if rp_type == '奖励' %}selected{% endif %}">奖励</option>
                    <option value="惩罚" {% if rp_type == '惩罚' %}selected{% endif %}">惩罚</option>
                </select>
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>编号</th>
                            <th>员工</th>
                            <th>部门</th>
                            <th>类型</th>
                            <th>类别</th>
                            <th>金额</th>
                            <th>原因</th>
                            <th>日期</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['rp_no'] }}</td>
                            <td>{{ item['employee_name'] }}</td>
                            <td>{{ item['department']|default('-') }}</td>
                            <td>
                                {% if item['type'] == '奖励' %}
                                <span class="badge badge-success">{{ item['type'] }}</span>
                                {% else %}
                                <span class="badge badge-danger">{{ item['type'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['category']|default('-') }}</td>
                            <td>¥{{ item['amount'] }}</td>
                            <td style="max-width: 200px;">{{ item['reason'][:30] }}</td>
                            <td>{{ item['rp_date'] }}</td>
                            <td>
                                <a href="{{ url_for('rp_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="9" class="text-center text-muted">暂无奖惩记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'rp', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}添加奖惩记录 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🏆</span> 添加奖惩记录</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">员工工号 *</label>
                            <input type="text" class="form-control" name="employee_no" required>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">员工姓名 *</label>
                            <input type="text" class="form-control" name="employee_name" required>
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">部门</label>
                    <input type="text" class="form-control" name="department">
                </div>
                <div class="row">
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">类型 *</label>
                            <select class="form-control" name="type">
                                <option value="奖励">奖励</option>
                                <option value="惩罚">惩罚</option>
                            </select>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">类别</label>
                            <input type="text" class="form-control" name="category">
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="form-group">
                            <label class="form-label">金额</label>
                            <input type="number" class="form-control" name="amount" value="0">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">奖惩日期</label>
                    <input type="date" class="form-control" name="rp_date">
                </div>
                <div class="form-group">
                    <label class="form-label">原因</label>
                    <textarea class="form-control" name="reason" rows="3"></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">批准人</label>
                    <input type="text" class="form-control" name="approver">
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('rp_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 11. 调岗调薪
os.makedirs(os.path.join(TEMPLATES_DIR, 'position_change'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'position_change', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}调岗调薪 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🔀</span> 调岗调薪管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('position_change_add') }}" class="btn btn-primary">+ 添加记录</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <input type="text" name="q" placeholder="搜索员工..." value="{{ keyword }}">
                <button type="submit" class="btn btn-primary">搜索</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>编号</th>
                            <th>员工</th>
                            <th>变动类型</th>
                            <th>原部门/岗位</th>
                            <th>新部门/岗位</th>
                            <th>生效日期</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['change_no'] }}</td>
                            <td>{{ item['employee_name'] }}</td>
                            <td><span class="badge badge-info">{{ item['change_type'] }}</span></td>
                            <td>{{ item['old_dept'] }} / {{ item['old_position'] }}</td>
                            <td>{{ item['new_dept'] }} / {{ item['new_position'] }}</td>
                            <td>{{ item['effective_date'] }}</td>
                            <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                            <td>
                                <a href="{{ url_for('position_change_delete', id=item['id']) }}" class="btn-link text-danger" onclick="return confirm('确定删除吗？')">删除</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="8" class="text-center text-muted">暂无调岗调薪记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'position_change', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}添加调岗调薪记录 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🔀</span> 添加调岗调薪记录</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 600px;">
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">员工工号 *</label>
                            <input type="text" class="form-control" name="employee_no" required>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">员工姓名 *</label>
                            <input type="text" class="form-control" name="employee_name" required>
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">变动类型</label>
                    <select class="form-control" name="change_type">
                        <option value="调岗">调岗</option>
                        <option value="调薪">调薪</option>
                        <option value="调岗调薪">调岗调薪</option>
                        <option value="晋升">晋升</option>
                        <option value="降职">降职</option>
                    </select>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <h4 style="font-size: 14px; color: #6c757d; margin-bottom: 10px;">原信息</h4>
                        <div class="form-group">
                            <label class="form-label">原部门</label>
                            <input type="text" class="form-control" name="old_dept">
                        </div>
                        <div class="form-group">
                            <label class="form-label">原岗位</label>
                            <input type="text" class="form-control" name="old_position">
                        </div>
                        <div class="form-group">
                            <label class="form-label">原薪资</label>
                            <input type="number" class="form-control" name="old_salary" value="0">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <h4 style="font-size: 14px; color: #6c757d; margin-bottom: 10px;">新信息</h4>
                        <div class="form-group">
                            <label class="form-label">新部门</label>
                            <input type="text" class="form-control" name="new_dept">
                        </div>
                        <div class="form-group">
                            <label class="form-label">新岗位</label>
                            <input type="text" class="form-control" name="new_position">
                        </div>
                        <div class="form-group">
                            <label class="form-label">新薪资</label>
                            <input type="number" class="form-control" name="new_salary" value="0">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">生效日期</label>
                    <input type="date" class="form-control" name="effective_date">
                </div>
                <div class="form-group">
                    <label class="form-label">变动原因</label>
                    <textarea class="form-control" name="reason" rows="3"></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">批准人</label>
                    <input type="text" class="form-control" name="approver">
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('position_change_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 12. 离职管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'resignation'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'resignation', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}离职管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📤</span> 离职管理</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}">全部状态</option>
                    <option value="待审批" {% if status == '待审批' %}selected{% endif %}">待审批</option>
                    <option value="已批准" {% if status == '已批准' %}selected{% endif %}">已批准</option>
                    <option value="已离职" {% if status == '已离职' %}selected{% endif %}">已离职</option>
                </select>
                <button type="submit" class="btn btn-primary">筛选</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>编号</th>
                            <th>员工</th>
                            <th>部门</th>
                            <th>岗位</th>
                            <th>类型</th>
                            <th>申请日期</th>
                            <th>最后工作日</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['res_no'] }}</td>
                            <td>{{ item['employee_name'] }}</td>
                            <td>{{ item['department']|default('-') }}</td>
                            <td>{{ item['position']|default('-') }}</td>
                            <td><span class="badge badge-info">{{ item['type']|default('-') }}</span></td>
                            <td>{{ item['apply_date']|default('-') }}</td>
                            <td>{{ item['last_date']|default('-') }}</td>
                            <td>
                                {% if item['status'] == '待审批' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% elif item['status'] == '已批准' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>
                                {% if item['status'] == '待审批' %}
                                <form method="POST" action="{{ url_for('resignation_approve', id=item['id']) }}" style="display: inline;">
                                    <button type="submit" class="btn-link">批准</button>
                                </form>
                                {% endif %}
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="9" class="text-center text-muted">暂无离职记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 13. 入职管理
os.makedirs(os.path.join(TEMPLATES_DIR, 'onboarding'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'onboarding', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}入职管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📥</span> 入职管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('onboarding_add') }}" class="btn btn-primary">+ 添加入职</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form class="search-bar" method="GET">
                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}">全部状态</option>
                    <option value="待入职" {% if status == '待入职' %}selected{% endif %}">待入职</option>
                    <option value="已发Offer" {% if status == '已发Offer' %}selected{% endif %}">已发Offer</option>
                    <option value="已入职" {% if status == '已入职' %}selected{% endif %}">已入职</option>
                    <option value="已取消" {% if status == '已取消' %}selected{% endif %}">已取消</option>
                </select>
                <button type="submit" class="btn btn-primary">筛选</button>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>编号</th>
                            <th>姓名</th>
                            <th>手机</th>
                            <th>邮箱</th>
                            <th>职位</th>
                            <th>部门</th>
                            <th>状态</th>
                            <th>创建时间</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['onboarding_no'] }}</td>
                            <td>{{ item['candidate_name'] }}</td>
                            <td>{{ item['phone']|default('-') }}</td>
                            <td>{{ item['email']|default('-') }}</td>
                            <td>{{ item['position']|default('-') }}</td>
                            <td>{{ item['department']|default('-') }}</td>
                            <td>
                                {% if item['status'] == '待入职' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% elif item['status'] == '已入职' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['created_at'] }}</td>
                        </tr>
                        {% else %}
                        <tr><td colspan="8" class="text-center text-muted">暂无入职记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'onboarding', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}添加入职记录 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📥</span> 添加入职记录</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">姓名 *</label>
                    <input type="text" class="form-control" name="candidate_name" required>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">手机</label>
                            <input type="text" class="form-control" name="phone">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">邮箱</label>
                            <input type="email" class="form-control" name="email">
                        </div>
                    </div>
                </div>
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">职位</label>
                            <input type="text" class="form-control" name="position">
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">部门</label>
                            <input type="text" class="form-control" name="department">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">保存</button>
                    <a href="{{ url_for('onboarding_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 14. 投票/问卷
os.makedirs(os.path.join(TEMPLATES_DIR, 'survey'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'survey', 'list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}投票问卷 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📊</span> 投票/问卷管理</h1>
    <div class="page-actions">
        <a href="{{ url_for('survey_add') }}" class="btn btn-primary">+ 创建投票</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>编号</th>
                            <th>标题</th>
                            <th>类型</th>
                            <th>截止日期</th>
                            <th>创建人</th>
                            <th>状态</th>
                            <th>创建时间</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['survey_no'] }}</td>
                            <td>{{ item['title'] }}</td>
                            <td><span class="badge badge-info">{{ item['type'] }}</span></td>
                            <td>{{ item['end_date']|default('-') }}</td>
                            <td>{{ item['creator']|default('-') }}</td>
                            <td>
                                {% if item['status'] == '进行中' %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-secondary">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['created_at'] }}</td>
                        </tr>
                        {% else %}
                        <tr><td colspan="7" class="text-center text-muted">暂无投票/问卷</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

with open(os.path.join(TEMPLATES_DIR, 'survey', 'form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}创建投票/问卷 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📊</span> 创建投票/问卷</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">标题 *</label>
                    <input type="text" class="form-control" name="title" required>
                </div>
                <div class="form-group">
                    <label class="form-label">类型</label>
                    <select class="form-control" name="type">
                        <option value="投票">投票</option>
                        <option value="问卷">问卷</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">描述</label>
                    <textarea class="form-control" name="description" rows="3"></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">选项（每行一个）</label>
                    <textarea class="form-control" name="options" rows="5" placeholder="选项A&#10;选项B&#10;选项C"></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">截止日期</label>
                    <input type="date" class="form-control" name="end_date">
                </div>
                <div class="form-group">
                    <label class="form-check-label">
                        <input type="checkbox" name="is_anonymous" checked> 匿名投票
                    </label>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">创建</button>
                    <a href="{{ url_for('survey_list') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 15. 积分商城
os.makedirs(os.path.join(TEMPLATES_DIR, 'points_mall'), exist_ok=True)
with open(os.path.join(TEMPLATES_DIR, 'points_mall', 'admin_list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}积分商城管理 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🎁</span> 积分商城管理</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <h3 style="margin-bottom: 20px;">添加商品</h3>
            <form method="POST" action="{{ url_for('points_mall_add') }}" style="margin-bottom: 30px;">
                <div class="row">
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="item_name" placeholder="商品名称" required>
                    </div>
                    <div class="col-md-2">
                        <input type="number" class="form-control" name="points" placeholder="积分" required>
                    </div>
                    <div class="col-md-2">
                        <input type="number" class="form-control" name="stock" placeholder="库存" value="0">
                    </div>
                    <div class="col-md-3">
                        <input type="text" class="form-control" name="description" placeholder="描述">
                    </div>
                    <div class="col-md-2">
                        <button type="submit" class="btn btn-primary">添加</button>
                    </div>
                </div>
            </form>

            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>商品名称</th>
                            <th>所需积分</th>
                            <th>库存</th>
                            <th>描述</th>
                            <th>状态</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['id'] }}</td>
                            <td>{{ item['item_name'] }}</td>
                            <td><span class="badge badge-warning">{{ item['points'] }} 积分</span></td>
                            <td>{{ item['stock'] }}</td>
                            <td>{{ item['description']|default('-') }}</td>
                            <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                        </tr>
                        {% else %}
                        <tr><td colspan="6" class="text-center text-muted">暂无商品</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# ========== 员工端模板 ==========

os.makedirs(os.path.join(TEMPLATES_DIR, 'employee'), exist_ok=True)

# 员工工作日志列表
with open(os.path.join(TEMPLATES_DIR, 'employee', 'worklog_list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}我的工作日志 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📝</span> 我的工作日志</h1>
    <div class="page-actions">
        <a href="{{ url_for('employee_worklog_add') }}" class="btn btn-primary">+ 写日志</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>类型</th>
                            <th>日期</th>
                            <th>工作内容</th>
                            <th>明日计划</th>
                            <th>状态</th>
                            <th>提交时间</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td><span class="badge badge-info">{{ item['log_type'] }}</span></td>
                            <td>{{ item['log_date'] }}</td>
                            <td style="max-width: 300px;">{{ item['content'][:50] }}...</td>
                            <td style="max-width: 200px;">{{ item['plan']|default('-')[:30] }}</td>
                            <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                            <td>{{ item['created_at'] }}</td>
                        </tr>
                        {% else %}
                        <tr><td colspan="6" class="text-center text-muted">暂无日志记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工写日志
with open(os.path.join(TEMPLATES_DIR, 'employee', 'worklog_form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}写工作日志 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📝</span> 写工作日志</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 600px;">
                <div class="row">
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">日志类型</label>
                            <select class="form-control" name="log_type">
                                <option value="日报">日报</option>
                                <option value="周报">周报</option>
                                <option value="月报">月报</option>
                            </select>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="form-group">
                            <label class="form-label">日期</label>
                            <input type="date" class="form-control" name="log_date">
                        </div>
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label">今日工作内容 *</label>
                    <textarea class="form-control" name="content" rows="6" required placeholder="请输入今日完成的工作内容..."></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">明日/下周计划</label>
                    <textarea class="form-control" name="plan" rows="4" placeholder="请输入计划..."></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label">遇到的问题</label>
                    <textarea class="form-control" name="problem" rows="3" placeholder="遇到的问题或需要的支持..."></textarea>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">提交</button>
                    <a href="{{ url_for('employee_worklogs') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工意见反馈列表
with open(os.path.join(TEMPLATES_DIR, 'employee', 'feedback_list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}我的反馈 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">💬</span> 我的反馈</h1>
    <div class="page-actions">
        <a href="{{ url_for('employee_feedback_add') }}" class="btn btn-primary">+ 提交反馈</a>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>反馈编号</th>
                            <th>类型</th>
                            <th>标题</th>
                            <th>状态</th>
                            <th>回复</th>
                            <th>提交时间</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['feedback_no'] }}</td>
                            <td><span class="badge badge-info">{{ item['type']|default('-') }}</span></td>
                            <td>{{ item['title'] }}</td>
                            <td>
                                {% if item['status'] == '待处理' %}
                                <span class="badge badge-warning">{{ item['status'] }}</span>
                                {% elif item['status'] == '处理中' %}
                                <span class="badge badge-info">{{ item['status'] }}</span>
                                {% else %}
                                <span class="badge badge-success">{{ item['status'] }}</span>
                                {% endif %}
                            </td>
                            <td>{{ item['reply']|default('暂无回复') }}</td>
                            <td>{{ item['created_at'] }}</td>
                        </tr>
                        {% else %}
                        <tr><td colspan="6" class="text-center text-muted">暂无反馈记录</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工提交反馈
with open(os.path.join(TEMPLATES_DIR, 'employee', 'feedback_form.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}提交反馈 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">💬</span> 提交意见反馈</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <form method="POST" style="max-width: 500px;">
                <div class="form-group">
                    <label class="form-label">反馈类型</label>
                    <select class="form-control" name="type">
                        <option value="建议">建议</option>
                        <option value="投诉">投诉</option>
                        <option value="Bug反馈">Bug反馈</option>
                        <option value="功能需求">功能需求</option>
                        <option value="其他">其他</option>
                    </select>
                </div>
                <div class="form-group">
                    <label class="form-label">标题 *</label>
                    <input type="text" class="form-control" name="title" required>
                </div>
                <div class="form-group">
                    <label class="form-label">详细内容 *</label>
                    <textarea class="form-control" name="content" rows="6" required></textarea>
                </div>
                <div class="form-group">
                    <label class="form-check-label">
                        <input type="checkbox" name="is_anonymous"> 匿名提交
                    </label>
                </div>
                <div class="form-group">
                    <button type="submit" class="btn btn-primary">提交</button>
                    <a href="{{ url_for('employee_feedback') }}" class="btn btn-secondary">取消</a>
                </div>
            </form>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工投票列表
with open(os.path.join(TEMPLATES_DIR, 'employee', 'survey_list.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}投票问卷 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">📊</span> 投票/问卷</h1>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr>
                            <th>标题</th>
                            <th>类型</th>
                            <th>截止日期</th>
                            <th>状态</th>
                            <th>操作</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for item in items %}
                        <tr>
                            <td>{{ item['title'] }}</td>
                            <td><span class="badge badge-info">{{ item['type'] }}</span></td>
                            <td>{{ item['end_date']|default('-') }}</td>
                            <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                            <td>
                                <a href="#" class="btn-link">参与</a>
                            </td>
                        </tr>
                        {% else %}
                        <tr><td colspan="5" class="text-center text-muted">暂无进行中的投票/问卷</td></tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工积分商城
with open(os.path.join(TEMPLATES_DIR, 'employee', 'points_mall.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}积分商城 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">🎁</span> 积分商城</h1>
    <div class="page-actions">
        <span class="badge badge-warning" style="font-size: 16px; padding: 8px 16px;">
            我的积分：{{ my_points['total_points'] - my_points['used_points'] if my_points else 0 }}
        </span>
    </div>
</div>

<div class="page-body">
    <div class="card">
        <div class="card-body">
            <div class="row">
                {% for item in items %}
                <div class="col-md-3" style="margin-bottom: 20px;">
                    <div class="product-card" style="border: 1px solid #e9ecef; border-radius: 12px; padding: 20px; text-align: center;">
                        <div style="font-size: 48px; margin-bottom: 15px;">🎁</div>
                        <h4 style="margin-bottom: 10px;">{{ item['item_name'] }}</h4>
                        <p style="color: #6c757d; font-size: 13px; margin-bottom: 15px;">{{ item['description']|default('-') }}</p>
                        <p><span class="badge badge-warning" style="font-size: 14px;">{{ item['points'] }} 积分</span></p>
                        <p style="font-size: 12px; color: #adb5bd;">库存：{{ item['stock'] }}</p>
                        <button class="btn btn-primary btn-sm" disabled>立即兑换</button>
                    </div>
                </div>
                {% else %}
                <div class="col-12 text-center text-muted py-5">暂无可兑换商品</div>
                {% endfor %}
            </div>
        </div>
    </div>
</div>
{% endblock %}
''')

# 员工签到
with open(os.path.join(TEMPLATES_DIR, 'employee', 'checkin.html'), 'w', encoding='utf-8') as f:
    f.write('''{% extends "layout.html" %}
{% block title %}签到打卡 - 智臻管理平台{% endblock %}
{% block content %}
<div class="page-header">
    <h1><span class="page-icon">✅</span> 签到打卡</h1>
</div>

<div class="page-body">
    <div class="card" style="text-align: center; padding: 40px;">
        <div class="checkin-display">
            <div style="font-size: 48px; margin-bottom: 20px;">🕐</div>
            <div style="font-size: 48px; font-weight: 300; margin-bottom: 10px;" id="current-time">--:--:--</div>
            <div style="font-size: 16px; color: #6c757d; margin-bottom: 30px;">{{ today }}</div>
            
            <form method="POST" action="{{ url_for('do_checkin') }}">
                <button type="submit" class="btn btn-primary btn-lg" style="width: 200px; height: 60px; font-size: 18px; border-radius: 30px;">
                    {% if today_checkin and today_checkin['checkout_time'] %}
                    今日已完成
                    {% elif today_checkin %}
                    签退
                    {% else %}
                    签到
                    {% endif %}
                </button>
            </form>

            {% if today_checkin %}
            <div style="margin-top: 30px;">
                <p>签到时间：{{ today_checkin['checkin_time']|default('-') }}</p>
                <p>签退时间：{{ today_checkin['checkout_time']|default('-') }}</p>
                <p>状态：<span class="badge badge-success">{{ today_checkin['status'] }}</span></p>
            </div>
            {% endif %}
        </div>
    </div>

    <div class="card">
        <div class="card-header">
            <h3>最近签到记录</h3>
        </div>
        <div class="card-body">
            <table class="table">
                <thead>
                    <tr>
                        <th>日期</th>
                        <th>签到时间</th>
                        <th>签退时间</th>
                        <th>状态</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in recent %}
                    <tr>
                        <td>{{ item['checkin_date'] }}</td>
                        <td>{{ item['checkin_time'] }}</td>
                        <td>{{ item['checkout_time']|default('-') }}</td>
                        <td><span class="badge badge-success">{{ item['status'] }}</span></td>
                    </tr>
                    {% else %}
                    <tr><td colspan="4" class="text-center text-muted">暂无记录</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
<script>
function updateTime() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString('zh-CN', { hour12: false });
    document.getElementById('current-time').textContent = timeStr;
}
updateTime();
setInterval(updateTime, 1000);
</script>
{% endblock %}
''')

print("所有模板文件已创建！")
