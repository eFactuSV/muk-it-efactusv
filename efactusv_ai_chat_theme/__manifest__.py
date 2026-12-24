{
    'name': 'eFactuSV AI Chat Theme',
    'summary': 'Enterprise workspace look for the MuK AI chat',
    'description': '''
        Restyles the MuK AI chat, its floating window and its systray menu as a
        compact, accessible workspace. SCSS and template inheritance only: no
        JavaScript files, no Python, no data. Uninstalling it restores the original.
    ''',
    'version': '18.0.1.0.0',
    'category': 'Productivity',
    'license': 'LGPL-3',
    'author': 'eFactuSV',
    'website': 'https://efactusv.com',
    'depends': [
        'muk_ai',
    ],
    'assets': {
        'web.assets_backend': [
            # El orden importa: tokens y base antes que los componentes.
            'efactusv_ai_chat_theme/static/src/scss/tokens.scss',
            'efactusv_ai_chat_theme/static/src/scss/foundation.scss',
            'efactusv_ai_chat_theme/static/src/scss/header.scss',
            'efactusv_ai_chat_theme/static/src/scss/sidebar.scss',
            'efactusv_ai_chat_theme/static/src/scss/messages.scss',
            'efactusv_ai_chat_theme/static/src/scss/markdown.scss',
            'efactusv_ai_chat_theme/static/src/scss/tools.scss',
            'efactusv_ai_chat_theme/static/src/scss/decisions.scss',
            'efactusv_ai_chat_theme/static/src/scss/panels.scss',
            'efactusv_ai_chat_theme/static/src/scss/composer.scss',
            'efactusv_ai_chat_theme/static/src/scss/window.scss',
            'efactusv_ai_chat_theme/static/src/scss/menus.scss',
            'efactusv_ai_chat_theme/static/src/scss/systray.scss',
            'efactusv_ai_chat_theme/static/src/scss/modules.scss',
            'efactusv_ai_chat_theme/static/src/xml/layout.xml',
            'efactusv_ai_chat_theme/static/src/xml/accessibility.xml',
        ],
        'web.assets_web_dark': [
            'efactusv_ai_chat_theme/static/src/scss/theme.dark.scss',
        ],
        'web.assets_unit_tests': [
            'efactusv_ai_chat_theme/static/tests/**/*.test.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
