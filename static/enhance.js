// 全局JavaScript增强功能 v2.0 - Toast/Loading/校验/快捷键/PWA
(function() {
    'use strict';

    // ================ 全局 Toast 提示 ================
    const Toast = {
        container: null,
        init() {
            if (this.container) return;
            this.container = document.createElement('div');
            this.container.className = 'toast-container-v2';
            this.container.innerHTML = `
                <style>
                .toast-container-v2 {
                    position: fixed; top: 80px; right: 20px; z-index: 99999;
                    display: flex; flex-direction: column; gap: 10px; max-width: 380px;
                }
                .toast-v2 {
                    background: white; border-radius: 12px; padding: 16px 20px;
                    box-shadow: 0 10px 40px rgba(0,0,0,0.15);
                    display: flex; align-items: flex-start; gap: 12px;
                    animation: toast-slide-in 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
                    border-left: 4px solid #6366f1;
                }
                @keyframes toast-slide-in {
                    from { transform: translateX(120%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
                .toast-v2.removing { animation: toast-slide-out 0.3s ease forwards; }
                @keyframes toast-slide-out {
                    to { transform: translateX(120%); opacity: 0; }
                }
                .toast-v2 .icon { font-size: 22px; flex-shrink: 0; line-height: 1.3; }
                .toast-v2 .content { flex: 1; }
                .toast-v2 .title { font-weight: 600; font-size: 14px; color: #1e293b; margin-bottom: 3px; }
                .toast-v2 .msg { font-size: 13px; color: #64748b; }
                .toast-v2.success { border-left-color: #22c55e; }
                .toast-v2.success .icon { color: #22c55e; }
                .toast-v2.error { border-left-color: #ef4444; }
                .toast-v2.error .icon { color: #ef4444; }
                .toast-v2.warning { border-left-color: #f59e0b; }
                .toast-v2.warning .icon { color: #f59e0b; }
                .toast-v2.info { border-left-color: #3b82f6; }
                .toast-v2.info .icon { color: #3b82f6; }
                .toast-progress { position: absolute; bottom: 0; left: 0; height: 3px; border-radius: 0 0 12px 12px;
                                  background: currentColor; opacity: 0.3; transition: width linear; }
                /* Loading 覆盖层 */
                .btn-loading { position: relative; pointer-events: none; opacity: 0.7; }
                .btn-loading::after { content: ''; position: absolute; top: 50%; left: 50%;
                                      width: 16px; height: 16px; margin: -8px 0 0 -8px;
                                      border: 2px solid rgba(255,255,255,0.3); border-top-color: white;
                                      border-radius: 50%; animation: spin 0.8s linear infinite; }
                @keyframes spin { to { transform: rotate(360deg); } }
                /* 全局加载遮罩 */
                .global-loader { position: fixed; inset: 0; background: rgba(0,0,0,0.4); z-index: 99998;
                                 display: flex; align-items: center; justify-content: center; }
                .global-loader .spinner { width: 50px; height: 50px; border: 4px solid rgba(255,255,255,0.2);
                                          border-top-color: white; border-radius: 50%;
                                          animation: spin 0.8s linear infinite; }
                </style>
            `;
            document.body.appendChild(this.container);
        },
        show(type, title, msg, duration = 4000) {
            this.init();
            const icons = { success: '✅', error: '❌', warning: '⚠️', info: 'ℹ️' };
            const toast = document.createElement('div');
            toast.className = `toast-v2 ${type}`;
            toast.innerHTML = `
                <div class="icon">${icons[type] || icons.info}</div>
                <div class="content">
                    <div class="title">${title || type}</div>
                    ${msg ? `<div class="msg">${msg}</div>` : ''}
                </div>
            `;
            if (duration > 0) {
                const progress = document.createElement('div');
                progress.className = 'toast-progress';
                progress.style.width = '100%';
                progress.style.animationDuration = duration + 'ms';
                progress.style.animationTimingFunction = 'linear';
                progress.style.animation = `toast-progress-shrink ${duration}ms linear forwards`;
                toast.style.position = 'relative';
                toast.appendChild(progress);
            }
            // 添加样式
            if (duration > 0) {
                const style = document.createElement('style');
                style.textContent = `@keyframes toast-progress-shrink { from { width: 100%; } to { width: 0%; } }`;
                document.head.appendChild(style);
            }
            this.container.appendChild(toast);
            toast.addEventListener('click', () => this.dismiss(toast));
            if (duration > 0) {
                setTimeout(() => this.dismiss(toast), duration);
            }
        },
        dismiss(toast) {
            if (!toast || !toast.parentNode) return;
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        },
        success(title, msg) { this.show('success', title, msg); },
        error(title, msg) { this.show('error', title, msg, 6000); },
        warning(title, msg) { this.show('warning', title, msg, 5000); },
        info(title, msg) { this.show('info', title, msg); }
    };
    window.Toast = Toast;

    // 保留旧的 showToast 兼容
    window.showToast = (msg, type) => Toast.show(type || 'info', msg);

    // ================ 全局加载遮罩 ================
    window.GlobalLoader = {
        show() {
            if (document.querySelector('.global-loader')) return;
            const loader = document.createElement('div');
            loader.className = 'global-loader';
            loader.innerHTML = '<div class="spinner"></div>';
            document.body.appendChild(loader);
        },
        hide() {
            const loader = document.querySelector('.global-loader');
            if (loader) loader.remove();
        }
    };

    // ================ 按钮 Loading 状态 ================
    window.setButtonLoading = function(btn, loading) {
        if (!btn) return;
        if (loading) {
            btn.dataset.originalText = btn.innerHTML;
            btn.classList.add('btn-loading');
            btn.disabled = true;
        } else {
            btn.classList.remove('btn-loading');
            btn.disabled = false;
            if (btn.dataset.originalText) btn.innerHTML = btn.dataset.originalText;
        }
    };

    // ================ 通用表单提交处理 ================
    window.initForm = function(formSelector, options = {}) {
        const form = document.querySelector(formSelector);
        if (!form) return;

        const defaults = {
            submitBtn: form.querySelector('[type="submit"]'),
            successRedirect: null,
            successMsg: '操作成功！',
            errorMsg: '操作失败，请重试',
            loadingText: '处理中...',
            ...options
        };

        form.addEventListener('submit', async function(e) {
            e.preventDefault();

            const btn = defaults.submitBtn || form.querySelector('[type="submit"]');
            const originalText = btn ? btn.innerHTML : '';

            // 设置loading
            if (btn) {
                btn.dataset.originalText = originalText;
                btn.classList.add('btn-loading');
                btn.disabled = true;
                btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>${defaults.loadingText}`;
            }

            try {
                const formData = new FormData(form);
                const url = form.action || window.location.href;
                const method = form.method || 'POST';

                const res = await fetch(url, {
                    method: method,
                    body: formData,
                    headers: { 'X-CSRF-Token': getCSRFToken() || '' }
                });

                const contentType = res.headers.get('content-type');
                let data;
                if (contentType && contentType.includes('application/json')) {
                    data = await res.json();
                } else {
                    const text = await res.text();
                    if (res.redirected && res.url) {
                        data = { redirect: res.url };
                    } else {
                        data = { html: text };
                    }
                }

                // 成功处理
                if (res.ok || data.success || res.redirected || (data.redirect)) {
                    Toast.success('成功', defaults.successMsg);
                    if (data.redirect || res.url) {
                        setTimeout(() => window.location.href = data.redirect || res.url, 800);
                    } else if (defaults.successRedirect) {
                        setTimeout(() => window.location.href = defaults.successRedirect, 800);
                    } else if (!options.noRefresh) {
                        setTimeout(() => location.reload(), 800);
                    }
                } else {
                    Toast.error('失败', data.error || data.message || defaults.errorMsg);
                }
            } catch (err) {
                console.error(err);
                Toast.error('错误', defaults.errorMsg + ': ' + err.message);
            } finally {
                if (btn) {
                    btn.classList.remove('btn-loading');
                    btn.disabled = false;
                    btn.innerHTML = originalText;
                }
            }
        });
    };

    // ================ 表单内联校验 ================
    window.initValidation = function(formSelector) {
        const form = document.querySelector(formSelector);
        if (!form) return;

        const rules = {
            required: (el) => el.value.trim() ? '' : '此字段不能为空',
            email: (el) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value) ? '' : '请输入有效的邮箱地址',
            phone: (el) => !el.value || /^1[3-9]\d{9}$/.test(el.value) ? '' : '请输入有效的手机号',
            number: (el) => !el.value || !isNaN(el.value) ? '' : '请输入数字',
            minLength: (el, len) => el.value.length >= len ? '' : `至少 ${len} 个字符`,
            maxLength: (el, len) => el.value.length <= len ? '' : `最多 ${len} 个字符`,
            pattern: (el, regex) => new RegExp(regex).test(el.value) ? '' : '格式不正确',
        };

        function showError(el, msg) {
            el.classList.add('is-invalid');
            el.classList.remove('is-valid');
            let feedback = el.parentElement.querySelector('.invalid-feedback');
            if (!feedback) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                el.parentElement.appendChild(feedback);
            }
            feedback.textContent = msg;
        }

        function showSuccess(el) {
            el.classList.remove('is-invalid');
            el.classList.add('is-valid');
            const feedback = el.parentElement.querySelector('.invalid-feedback');
            if (feedback) feedback.remove();
        }

        function validate(el) {
            const rule = el.dataset.rule;
            if (!rule) return true;
            const parts = rule.split(':');
            const ruleName = parts[0];
            const ruleArg = parts[1];
            const validator = rules[ruleName];
            if (!validator) return true;
            const msg = validator(el, ruleArg ? parseInt(ruleArg) : ruleArg);
            if (msg) {
                showError(el, msg);
                return false;
            }
            if (el.value.trim()) showSuccess(el);
            return true;
        }

        // 失焦验证
        form.querySelectorAll('[data-rule]').forEach(el => {
            el.addEventListener('blur', () => validate(el));
            el.addEventListener('input', () => {
                if (el.classList.contains('is-invalid')) validate(el);
            });
        });

        // 提交前全验证
        form.addEventListener('submit', function(e) {
            let valid = true;
            form.querySelectorAll('[data-rule]').forEach(el => {
                if (!validate(el)) valid = false;
            });
            if (!valid) {
                e.preventDefault();
                Toast.warning('请修正表单中的错误');
            }
        });
    };

    // ================ 批量选择 ================
    window.initBatchSelect = function(options = {}) {
        const defaults = {
            tableSelector: 'table',
            checkboxClass: 'row-checkbox',
            selectAllId: 'selectAll',
            batchActionsId: 'batchActions',
            batchBtns: '[data-batch-action]',
            ...options
        };

        const table = document.querySelector(defaults.tableSelector);
        const selectAll = document.getElementById(defaults.selectAllId);
        const batchActions = document.getElementById(defaults.batchActionsId);

        if (!table || !selectAll || !batchActions) return;

        // 全选
        selectAll.addEventListener('change', function() {
            table.querySelectorAll('.' + defaults.checkboxClass).forEach(cb => {
                cb.checked = this.checked;
            });
            updateBatchUI();
        });

        // 单选
        table.addEventListener('change', function(e) {
            if (e.target.classList.contains(defaults.checkboxClass)) {
                updateBatchUI();
                // 检查是否全选
                const all = table.querySelectorAll('.' + defaults.checkboxClass);
                const checked = table.querySelectorAll('.' + defaults.checkboxClass + ':checked');
                selectAll.checked = all.length === checked.length;
                selectAll.indeterminate = checked.length > 0 && checked.length < all.length;
            }
        });

        function updateBatchUI() {
            const checked = table.querySelectorAll('.' + defaults.checkboxClass + ':checked');
            batchActions.style.display = checked.length > 0 ? 'block' : 'none';
            const countEl = batchActions.querySelector('.selected-count');
            if (countEl) countEl.textContent = checked.length;
        }

        // 批量操作按钮
        batchActions.querySelectorAll('[data-batch-action]').forEach(btn => {
            btn.addEventListener('click', async function() {
                const action = this.dataset.batchAction;
                const ids = Array.from(table.querySelectorAll('.' + defaults.checkboxClass + ':checked'))
                    .map(cb => cb.value);
                if (!ids.length) return;

                if (action === 'delete') {
                    if (!confirm(`确定要删除选中的 ${ids.length} 项吗？`)) return;
                    await fetch(this.dataset.url || window.location.pathname, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': getCSRFToken() || '' },
                        body: JSON.stringify({ action: 'batch_delete', ids: ids })
                    }).then(r => r.json()).then(data => {
                        if (data.success) {
                            Toast.success('删除成功');
                            location.reload();
                        } else {
                            Toast.error('删除失败', data.error);
                        }
                    }).catch(e => Toast.error('删除失败', e.message));
                } else if (action === 'approve') {
                    await fetch(this.dataset.url || window.location.pathname, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': getCSRFToken() || '' },
                        body: JSON.stringify({ action: 'batch_approve', ids: ids })
                    }).then(r => r.json()).then(data => {
                        if (data.success) {
                            Toast.success('审批成功');
                            location.reload();
                        } else {
                            Toast.error('审批失败', data.error);
                        }
                    }).catch(e => Toast.error('审批失败', e.message));
                } else if (action === 'export') {
                    // 导出选中的
                    window.location.href = this.dataset.url + '?ids=' + ids.join(',');
                }
            });
        });
    };

    // ================ 快捷键支持 ================
    function initShortcuts() {
        document.addEventListener('keydown', function(e) {
            // Ctrl/Cmd + S = 保存
            if ((e.ctrlKey || e.metaKey) && e.key === 's') {
                e.preventDefault();
                const btn = document.querySelector('[type="submit"]:not(:disabled)');
                if (btn) { btn.click(); Toast.info('正在保存...'); }
            }
            // Ctrl/Cmd + F = 聚焦搜索
            if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
                e.preventDefault();
                const search = document.getElementById('globalSearchInput') || document.querySelector('[type="search"]');
                if (search) search.focus();
            }
            // Ctrl/Cmd + N = 新建
            if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
                e.preventDefault();
                const addLink = document.querySelector('a[href*="/add"], a[href*="/form"], a[href*="/create"]');
                if (addLink) window.location.href = addLink.href;
            }
            // Escape = 关闭弹窗
            if (e.key === 'Escape') {
                const modal = bootstrap.Modal?.getInstance(document.querySelector('.modal.show'));
                if (modal) modal.hide();
            }
        });
    }

    // ================ 敏感数据脱敏 ================
    window.initDataMask = function() {
        document.querySelectorAll('[data-mask]').forEach(el => {
            const type = el.dataset.mask;
            const original = el.dataset.original || el.textContent;
            let masked = original;

            if (type === 'phone') masked = original.replace(/(\d{3})\d{4}(\d{4})/, '$1****$2');
            else if (type === 'idcard') masked = original.replace(/(\d{4})\d+(\d{4})/, '$1**********$2');
            else if (type === 'salary') masked = '¥****';
            else if (type === 'bank') masked = original.replace(/(\d{4})\d+(\d{4})/, '$1 **** **** $2');
            else masked = original.replace(/.(?=.{4})/g, '*');

            el.textContent = masked;
            el.style.cursor = 'pointer';
            el.title = '点击显示完整信息';
            el.addEventListener('click', function() {
                if (this.textContent === masked || this.textContent.includes('*')) {
                    this.textContent = original;
                    this.dataset.original = original;
                } else {
                    this.textContent = masked;
                }
            });
        });
    };

    // ================ 操作引导 Tour ================
    window.initTour = function() {
        const tourKey = 'zhizhen_tour_done';
        if (localStorage.getItem(tourKey)) return;

        const steps = [
            { el: '.topbar', text: '顶部导航栏：搜索、主题切换、消息通知、个人信息' },
            { el: '.sidebar', text: '左侧菜单：按模块分组所有功能' },
            { el: '.main-content', text: '主内容区：显示当前页面内容' },
            { el: '.fab-ai', text: 'AI助手：随时为您解答问题' },
        ];

        let currentStep = 0;
        const overlay = document.createElement('div');
        overlay.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,0.5);z-index:99990;cursor:pointer;';
        overlay.onclick = function() {
            overlay.remove();
            document.querySelectorAll('.tour-bubble').forEach(b => b.remove());
            localStorage.setItem(tourKey, 'true');
        };
        document.body.appendChild(overlay);

        function showStep() {
            if (currentStep >= steps.length) {
                overlay.remove();
                document.querySelectorAll('.tour-bubble').forEach(b => b.remove());
                localStorage.setItem(tourKey, 'true');
                Toast.success('引导完成', '祝您使用愉快！');
                return;
            }
            const step = steps[currentStep];
            const target = document.querySelector(step.el);
            if (!target) {
                currentStep++;
                showStep();
                return;
            }

            const rect = target.getBoundingClientRect();
            const bubble = document.createElement('div');
            bubble.style.cssText = `position:fixed;left:${Math.min(rect.left + rect.width/2, window.innerWidth - 160)}px;top:${rect.bottom + 15}px;
                transform:translateX(-50%);background:white;padding:16px 20px;border-radius:12px;
                box-shadow:0 10px 30px rgba(0,0,0,0.2);z-index:99999;max-width:300px;
                font-size:14px;line-height:1.5;border:1px solid #e2e8f0;`;
            bubble.innerHTML = `
                <div style="margin-bottom:12px;color:#333;font-weight:500">${step.text}</div>
                <div style="display:flex;justify-content:space-between;align-items:center">
                    <span style="color:#888;font-size:12px">${currentStep + 1} / ${steps.length}</span>
                    <div>
                        ${currentStep > 0 ? '<button onclick="window._tourPrev()" style="padding:6px 12px;border:1px solid #ddd;background:white;border-radius:6px;margin-right:8px;cursor:pointer;font-size:13px">上一步</button>' : ''}
                        <button onclick="window._tourNext()" style="padding:6px 16px;background:#6366f1;color:white;border:none;border-radius:6px;cursor:pointer;font-size:13px">${currentStep === steps.length - 1 ? '完成' : '下一步'}</button>
                        <button onclick="window._tourSkip()" style="padding:6px 12px;border:none;background:none;color:#888;cursor:pointer;margin-left:8px;font-size:13px">跳过</button>
                    </div>
                </div>
            `;
            document.querySelectorAll('.tour-bubble').forEach(b => b.remove());
            bubble.className = 'tour-bubble';
            document.body.appendChild(bubble);
        }

        window._tourNext = function(e) { if(e) e.stopPropagation(); currentStep++; document.querySelectorAll('.tour-bubble').forEach(b => b.remove()); showStep(); };
        window._tourPrev = function(e) { if(e) e.stopPropagation(); currentStep--; document.querySelectorAll('.tour-bubble').forEach(b => b.remove()); showStep(); };
        window._tourSkip = function(e) { if(e) e.stopPropagation(); overlay.remove(); document.querySelectorAll('.tour-bubble').forEach(b => b.remove()); localStorage.setItem(tourKey, 'true'); };

        setTimeout(() => {
            try {
                showStep();
            } catch(err) {
                overlay.remove();
                localStorage.setItem(tourKey, 'true');
            }
        }, 500);

        const tourBtn = document.createElement('button');
        tourBtn.className = 'btn btn-sm btn-outline-secondary';
        tourBtn.innerHTML = '🏁 引导';
        tourBtn.style.cssText = 'position:fixed;bottom:20px;left:20px;z-index:99989;';
        tourBtn.onclick = () => { currentStep = 0; overlay.style.display = 'block'; showStep(); };
        document.body.appendChild(tourBtn);
    };

    // ================ 响应式处理 ================
    function initResponsive() {
        // 抽屉式侧边栏（移动端）
        const sidebar = document.querySelector('.sidebar');
        const overlay = document.querySelector('.sidebar-overlay');
        if (sidebar && window.innerWidth <= 768) {
            sidebar.classList.add('drawer');
            // 移动端隐藏侧边栏
            if (!sidebar.classList.contains('open')) {
                sidebar.style.transform = 'translateX(-100%)';
            }

            // 汉堡菜单
            let hamburger = document.querySelector('.hamburger-btn');
            if (!hamburger) {
                hamburger = document.createElement('button');
                hamburger.className = 'hamburger-btn';
                hamburger.innerHTML = '☰';
                hamburger.style.cssText = 'position:fixed;top:12px;left:15px;z-index:9999;background:#6366f1;color:white;border:none;border-radius:8px;padding:8px 12px;font-size:18px;';
                hamburger.onclick = () => {
                    sidebar.classList.toggle('open');
                    sidebar.style.transform = sidebar.classList.contains('open') ? 'translateX(0)' : 'translateX(-100%)';
                };
                document.body.appendChild(hamburger);
            }

            // 点击遮罩关闭
            if (overlay) {
                overlay.addEventListener('click', () => {
                    sidebar.classList.remove('open');
                    sidebar.style.transform = 'translateX(-100%)';
                });
            }
        }
    }

    // ================ PWA 支持 ================
    async function initPWA() {
        if (!('serviceWorker' in navigator)) return;
        try {
            await navigator.serviceWorker.register('/sw.js');
        } catch (e) { console.log('SW register failed:', e); }
    }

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
            if (q.length < 2) { resultsBox.classList.remove('active'); return; }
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
                            </a>`).join('');
                        resultsBox.classList.add('active');
                    } else {
                        resultsBox.innerHTML = '<div class="search-result-item"><div class="info"><div class="sub">无结果</div></div></div>';
                        resultsBox.classList.add('active');
                    }
                } catch (e) { console.error(e); }
            }, 300);
        });
        document.addEventListener('click', function(e) {
            if (!searchBox.contains(e.target)) resultsBox.classList.remove('active');
        });
        searchInput.addEventListener('keypress', function(e) {
            if (e.keyCode === 13) {
                const q = this.value.trim();
                if (q) window.location.href = '/search?q=' + encodeURIComponent(q);
            }
        });
    }

    // ================ 主题切换 ================
    function initTheme() {
        const saved = localStorage.getItem('theme') || 'light';
        if (saved === 'dark') document.body.classList.add('dark-mode');
        updateThemeIcon();
    }
    function toggleTheme() {
        document.body.classList.toggle('dark-mode');
        const theme = document.body.classList.contains('dark-mode') ? 'dark' : 'light';
        localStorage.setItem('theme', theme);
        fetch('/api/theme', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ theme: theme })
        });
        updateThemeIcon();
        Toast.success('主题已切换到' + (theme === 'dark' ? '🌙 暗色' : '☀️ 亮色'));
    }
    function updateThemeIcon() {
        const btn = document.getElementById('themeToggle');
        if (btn) btn.textContent = document.body.classList.contains('dark-mode') ? '☀️' : '🌙';
    }

    // ================ 未读消息 ================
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
                } else { badge.style.display = 'none'; }
            } catch (e) {}
        }, 30000);
    }

    // ================ 工具函数 ================
    function escapeHtml(s) {
        if (s === null || s === undefined) return '';
        return String(s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
    }
    function getCSRFToken() {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : '';
    }

    // 增强 fetch，自动附加 CSRF
    const _fetch = window.fetch;
    window.fetch = function(url, options = {}) {
        if (options.method && !['GET','HEAD','OPTIONS'].includes(options.method)) {
            options.headers = options.headers || {};
            if (!options.headers['X-CSRF-Token'] && !options.headers['x-csrf-token']) {
                options.headers['X-CSRF-Token'] = getCSRFToken();
            }
        }
        return _fetch(url, options);
    };

    // 暴露全局
    window.UI = { toggleTheme, showToast: Toast.show.bind(Toast), escapeHtml, getCSRFToken };

    // ================ 初始化 ================
    document.addEventListener('DOMContentLoaded', function() {
        initGlobalSearch();
        initTheme();
        initUnreadCount();
        initShortcuts();
        initResponsive();
        initDataMask();
        initTour();
        initPWA();
        // 自动初始化表单
        document.querySelectorAll('form[data-ajax]').forEach(form => {
            window.initForm('form[data-ajax="' + form.dataset.ajax + '"]');
        });
        // 自动初始化验证
        document.querySelectorAll('[data-rule]').forEach(() => {
            const form = document.querySelector('form');
            if (form) window.initValidation('form');
        });
    });
})();
