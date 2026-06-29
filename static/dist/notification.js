/* 通知系统前端 */

const NotificationSystem = {
  init() {
    this.loadNotifications();
    this.updateUnreadBadge();
    this.bindEvents();
    setInterval(() => this.updateUnreadBadge(), 30000);
  },
  
  bindEvents() {
    document.addEventListener('click', (e) => {
      const panel = document.getElementById('notification-panel');
      const bell = document.getElementById('notification-bell');
      if (panel && !panel.contains(e.target) && !bell.contains(e.target)) {
        panel.style.display = 'none';
      }
    });
  },
  
  async loadNotifications() {
    try {
      const res = await fetch('/api/notifications');
      const data = await res.json();
      this.renderNotifications(data);
    } catch (e) {
      console.error('加载通知失败:', e);
    }
  },
  
  renderNotifications(notifications) {
    const list = document.getElementById('notification-list');
    if (!list) return;
    
    if (!notifications.length) {
      list.innerHTML = '<div class="notification-empty">暂无通知</div>';
      return;
    }
    
    list.innerHTML = notifications.map(n => `
      <div class="notification-item ${n.is_read ? 'read' : 'unread'}" 
           onclick="NotificationSystem.markAsRead(${n.id})">
        <div class="notif-type-dot ${this.getTypeClass(n.type)}"></div>
        <div class="notif-content">
          <div class="notif-title">${n.title}</div>
          <div class="notif-desc">${n.content || ''}</div>
          <div class="notif-time">${n.created_at || ''}</div>
        </div>
      </div>
    `).join('');
  },
  
  getTypeClass(type) {
    const map = {
      '系统': 'type-system',
      '工资': 'type-salary',
      '审批': 'type-approval',
      '公告': 'type-notice',
      '提醒': 'type-reminder'
    };
    return map[type] || 'type-system';
  },
  
  async updateUnreadBadge() {
    try {
      const res = await fetch('/api/notifications/unread_count');
      const data = await res.json();
      const badge = document.getElementById('unread-badge');
      if (badge) {
        if (data.count > 0) {
          badge.style.display = 'flex';
          badge.textContent = data.count > 99 ? '99+' : data.count;
        } else {
          badge.style.display = 'none';
        }
      }
    } catch (e) {}
  },
  
  async markAsRead(id) {
    try {
      await fetch(`/api/notifications/${id}/read`, { method: 'POST' });
      this.loadNotifications();
      this.updateUnreadBadge();
    } catch (e) {}
  },
  
  async markAllRead() {
    try {
      await fetch('/api/notifications/read_all', { method: 'POST' });
      this.loadNotifications();
      this.updateUnreadBadge();
    } catch (e) {}
  },
  
  togglePanel(e) {
    e.stopPropagation();
    const panel = document.getElementById('notification-panel');
    if (panel) {
      panel.style.display = panel.style.display === 'none' ? 'block' : 'none';
      if (panel.style.display === 'block') {
        this.loadNotifications();
      }
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('notification-bell')) {
    NotificationSystem.init();
  }
});
