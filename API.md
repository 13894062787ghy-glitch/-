# API 文档

> 智臻管理平台 RESTful API 文档
> 版本: 2.0.0

## 📋 目录

- [认证](#认证)
- [全局搜索](#全局搜索)
- [通知公告](#通知公告)
- [消息中心](#消息中心)
- [附件管理](#附件管理)
- [数据备份](#数据备份)
- [操作日志](#操作日志)
- [AI 助手](#ai-助手)
- [主题切换](#主题切换)
- [数据导出](#数据导出)
- [健康检查](#健康检查)

## 🔐 认证

所有 API（除登录和健康检查外）需要登录会话。
所有非 GET 请求需要 CSRF Token。

### 登录
```
POST /login
Content-Type: application/x-www-form-urlencoded

username=admin&password=123456
```

## 🔍 全局搜索

### 搜索
```
GET /api/search?q=关键词
```

**响应示例**:
```json
{
  "results": [
    {
      "type": "employee",
      "title": "张三 (E001)",
      "subtitle": "员工 - 技术部",
      "url": "/employee/info?id=1",
      "icon": "👤"
    }
  ],
  "count": 1
}
```

## 📢 通知公告

### 公告列表
```
GET /announcement/list
```

### 公告详情
```
GET /announcement/<id>
```

### 发布公告（管理员）
```
GET|POST /announcement/add
```

## 💬 消息中心

### 未读消息数
```
GET /api/message/unread_count
```

**响应**:
```json
{ "unread": 3 }
```

### 发送消息（管理员）
```
POST /api/message/send
Content-Type: application/json

{ "title": "标题", "content": "内容", "target": "all" }
```

### 标记已读
```
POST /api/message/mark_read/<msg_id>
```

## 📎 附件管理

### 上传附件
```
POST /api/upload
Content-Type: multipart/form-data

file=<文件>
related_type=leave
related_id=123
subdir=general
```

**响应**:
```json
{
  "success": true,
  "id": 1,
  "filename": "abc.jpg",
  "original_name": "photo.jpg",
  "file_size": 102400,
  "url": "/attachment/1"
}
```

**限制**:
- 允许类型：jpg/png/gif/pdf/doc/xls/ppt/txt/zip/rar/mp4/mp3
- 最大大小：50MB

### 下载附件
```
GET /attachment/<id>
```

### 删除附件
```
DELETE /api/attachment/<id>
```

### 查询业务附件
```
GET /api/attachments?related_type=leave&related_id=123
```

## 💾 数据备份

### 创建备份
```
POST /api/backup/create
Content-Type: application/json

{ "name": "manual_20260625" }
```

### 备份列表
```
GET /admin/backup
```

### 下载备份
```
GET /api/backup/<id>/download
```

### 删除备份
```
DELETE /api/backup/<id>
```

### 恢复备份
```
POST /api/backup/<id>/restore
```

## 📋 操作日志

### 操作日志查询
```
GET /admin/logs/operation?page=1&username=admin&module=auth&start=2026-06-01&end=2026-06-30
```

### 登录日志查询
```
GET /admin/logs/login?status=success&username=admin
```

## 🤖 AI 助手

### 智能问答
```
POST /api/ai/ask
Content-Type: application/json

{ "question": "怎么请假？" }
```

**响应**:
```json
{
  "success": true,
  "response": "您可以通过【我的工作台 → 请假申请】提交请假申请...",
  "module": "leave",
  "action": "leave/add",
  "matched_keyword": "请假"
}
```

### 获取智能建议
```
GET /api/ai/suggestions
```

**响应**:
```json
{
  "suggestions": ["您有 12 个待审批，建议优先处理..."],
  "anomalies": [
    { "type": "attendance", "severity": "warning", "description": "..." }
  ]
}
```

## 🌓 主题切换

### 切换主题
```
POST /api/theme
Content-Type: application/json

{ "theme": "dark" }  // 或 "light"
```

## 📊 数据导出

### 通用数据导出
```
GET /api/export/<table>?start_date=2026-01-01&end_date=2026-12-31
```

**支持的表**:
- `salary_info` - 工资（员工仅能导出自己）
- `employees` - 员工（仅管理员）
- `attendance_records` - 考勤
- `leave_requests` - 请假
- `reimbursement_requests` - 报销
- `performance_records` - 绩效

**响应**: Excel 文件下载

## ❤️ 健康检查

### 服务健康
```
GET /api/health
```

**响应**:
```json
{
  "status": "ok",
  "version": "2.0.0",
  "time": "2026-06-25 10:30:00"
}
```

## 🔒 安全说明

### CSRF 防护
所有非 GET 请求需要在 Header 中携带 CSRF Token:
```
X-CSRF-Token: <token>
```
或在表单中包含 `csrf_token` 字段。

### 登录限制
- 5次失败后锁定15分钟
- 锁定信息在 `login_logs` 表中可查

### 错误响应
- `400` - 请求参数错误
- `403` - CSRF验证失败或权限不足
- `404` - 资源不存在
- `500` - 服务器内部错误

## 📚 错误码

| 状态码 | 含义 |
|--------|------|
| 200 | 成功 |
| 302 | 重定向（未登录） |
| 400 | 请求错误 |
| 403 | 禁止访问（权限/CSRF） |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

## 🔗 完整模块

| 模块 | 路径前缀 | 说明 |
|------|---------|------|
| 工资管理 | /salary | 工资记录、统计 |
| 考勤管理 | /attendance | 打卡、统计 |
| 请假管理 | /leave | 请假申请、审批 |
| 绩效管理 | /performance | 考核、目标 |
| 资产管理 | /device | 设备、库存 |
| 采购供应 | /procurement | 供应商、采购 |
| 审批中心 | /approval | 统一审批 |
| 部门管理 | /department | 组织架构 |
| 角色权限 | /role | RBAC权限 |
| 项目管理 | /project | 项目协作 |
| 培训管理 | /training | 课程、记录 |
| 招聘管理 | /recruitment | 简历、面试 |
| 员工自助 | /employee | 员工端 |
| 通知公告 | /announcement | 公告发布 |
| AI助手 | /ai | 智能问答 |
| 系统监控 | /admin | 监控、备份、日志 |
