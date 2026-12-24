from __future__ import annotations

from odoo.tests import HttpCase, no_retry, tagged


@tagged('post_install', '-at_install')
class TestHoot(HttpCase):
    """Run the HOOT tests of the theme."""

    # ----------------------------------------------------------
    # Tests
    # ----------------------------------------------------------

    @no_retry
    def test_hoot_efactusv_ai_chat_theme(self):
        self.browser_js(
            '/web/tests?headless&loglevel=2&preset=desktop&timeout=15000'
            '&tag=efactusv_ai_chat_theme',
            '',
            '',
            login='admin',
            timeout=600,
            success_signal='[HOOT] Test suite succeeded',
            error_checker=lambda message: '[HOOT]' not in message,
        )
