// 全局JavaScript增强功能
(function() {
    'use strict';

    // ================ 全局搜索 ================
    let searchTimeout = null;
    function initGlobalSearch() {
        const searchInput = document.getElementById('globalSearchInput');
        const searchBox = document.querySelector('.global-search-box');
        if (!searchInput || !searchBox) return;

        const resultsBox = document.createElement('div');
        resultsBox.className = 'global-search-results';
        searchBox.appendChild(resultsBox);

        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            const q = this.value.trim();
            if (q.length < 2) {
                resultsBox.classList.remove('active');
                return;
            }
            searchTimeout = setTimeout(async () => {
                try {
                    const res = await fetch('/api/search?q=' + encodeURIComponent(q));
                    const data = await res.json();
                    if (data.results && data.results.length > 0) {
                        resultsBox.innerHTML = data.results.map(r => `
                            <a href="${r.url}" class="search-result-item" style="text-decoration:none;color:inherit;">
                                <div class="icon">${r.icon || '📄'}</div>
                                <div class="info">
                                    <div class="title">${escapeHtml(r.title)}</div>
                                    <div class="sub">${escapeHtml(r.subtitle || '')}</div>
                                </div>
                            </a>
                        `).join('');
                        resultsBox.classList.add('active');
                    } else {
                        resultsBox.innerHTML = '<div class="search-result-item"><div class="info"><div class="sub">无结果</div></div></div>';
                        resultsBox.classList.add('active');
                    }
                } catch (e) {
                    console.error(e);
                }
            }, 300);
        });

        // 点击其他区域关闭
        document.addEventListener('click', function(e) {
            if (!searchBox.contains(e.target)) {
                resultsBox.classList.remove('active');
            }
        });

        // 回车跳到搜索页
        searchInput.addEventListener('keypress', function(e) {
            if (e.keyCode === 13) {
                const q = this.value.trim();
                if (q) {
                    window.location.href = '/search?q=' + encodeURIComponent(q);
                }
            }
        });
    }

    // ================ 主题切换 ================
    function initTheme() {
        const saved = localStorage.getItem('theme') || 'light';
        if (saved === 'dark') {
            document.body.classList.add('dark-mode');
        }
        updateThemeIcon();
    }

    function toggleTheme() {
        document.body.classList.toggle('dark-mode');
        const theme = document.body.classList.contains('dark-mode') ? 'dark' : 'light';
        localStorage.setItem('theme', theme);
        fetch('/api/theme', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ theme: theme })
        });
        updateThemeIcon();
    }

    function updateThemeIcon() {
        const btn = document.getElementById('themeToggle');
        if (btn) {
            btn.textContent = document.body.classList.contains('dark-mode') ? '☀️' : '🌙';
        }
    }

    // ================ 未读消息数 ================
    function initUnreadCount() {
        const badge = document.getElementById('unreadBadge');
        if (!badge) return;
        setInterval(async () => {
            try {
                const res = await fetch('/api/message/unread_count');
                const data = await res.json();
                if (data.unread > 0) {
                    badge.textContent = data.unread > 99 ? '99+' : data.unread;
                    badge.style.display = 'inline-block';
                } else {
                    badge.style.display = 'none';
                }
            } catch (e) {}
        }, 30000);  // 每30秒
    }

    // ================ 工具函数 ================
    function escapeHtml(s) {
        if (s === null || s === undefined) return '';
        return String(s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
    }

    function showToast(message, type = 'info') {
        let container = document.querySelector('.toast-container');
        if (!container) {
            container = document.createElement('div');
            container.className = 'toast-container';
            document.body.appendChild(container);
        }
        const toast = document.createElement('div');
        toast.className = 'toast-item ' + type;
        toast.textContent = message;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transition = 'opacity 0.3s';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // ================ CSRF Token ================
    function getCSRFToken() {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : '';
    }

    // 注入CSRF token到所有fetch
    const originalFetch = window.fetch;
    window.fetch = function(url, options) {
        options = options || {};
        if (options.method && options.method !== 'GET' && !options.headers) {
            options.headers = {};
        }
        if (options.method && options.method !== 'GET') {
            if (typeof options.headers === 'object' && !(options.headers instanceof Headers)) {
                if (!options.headers['X-CSRF-Token'] && !options.headers['x-csrf-token']) {
                    options.headers['X-CSRF-Token'] = getCSRFToken();
                }
            }
        }
        return originalFetch(url, options);
    };

    // 暴露到全局
    window.UI = { toggleTheme, showToast, escapeHtml, getCSRFToken };

    // 初始化
    document.addEventListener('DOMContentLoaded', function() {
        initGlobalSearch();
        initTheme();
        initUnreadCount();
    });
})();
