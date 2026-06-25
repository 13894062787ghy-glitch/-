"""
国际化(i18n)支持模块
"""
import json
import os

LOCALES_DIR = os.path.join(os.path.dirname(__file__), 'locales')
DEFAULT_LOCALE = 'zh_CN'
_translations = {}


def load_translations(locale=DEFAULT_LOCALE):
    """加载翻译文件"""
    global _translations
    if locale not in _translations:
        file_path = os.path.join(LOCALES_DIR, f'{locale}.json')
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                _translations[locale] = json.load(f)
        else:
            _translations[locale] = {}
    return _translations[locale]


def t(key, locale=None, **kwargs):
    """翻译函数"""
    if not locale:
        from flask import session
        locale = session.get('locale', DEFAULT_LOCALE)
    translations = load_translations(locale)
    text = translations.get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def init_i18n(app):
    """初始化国际化"""
    from flask import session, request, g

    @app.before_request
    def detect_locale():
        # 优先从URL参数
        locale = request.args.get('lang')
        if locale and locale in ('zh_CN', 'en_US'):
            session['locale'] = locale
        # 其次从Session
        elif 'locale' not in session:
            # 浏览器语言
            best = request.accept_languages.best_match(['zh_CN', 'en_US'])
            session['locale'] = best or DEFAULT_LOCALE
        g.locale = session.get('locale', DEFAULT_LOCALE)

    @app.context_processor
    def inject_i18n():
        return {
            't': t,
            'current_locale': session.get('locale', DEFAULT_LOCALE)
        }

    @app.route('/api/locale/<locale>')
    def switch_locale(locale):
        if locale in ('zh_CN', 'en_US'):
            session['locale'] = locale
            return {'success': True, 'locale': locale}
        return {'success': False}, 400

    return app
