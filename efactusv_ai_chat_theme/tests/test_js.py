from __future__ import annotations

from odoo.tests import HttpCase, no_retry, tagged


@tagged('post_install', '-at_install')
class TestHoot(HttpCase):
    """Run the HOOT tests of the theme."""

    # ----------------------------------------------------------
    # Helper
    # ----------------------------------------------------------

    def _run_hoot(self, size: str, options: str = '') -> None:
        """Run the tests in a window of that size, which the styles depend on."""
        self.browser_size = size
        self.browser_js(
            '/web/tests?headless&loglevel=2&timeout=15000'
            f'&tag=efactusv_ai_chat_theme{options}',
            '',
            '',
            login='admin',
            timeout=600,
            success_signal='[HOOT] Test suite succeeded',
            error_checker=lambda message: '[HOOT]' not in message,
        )

    # ----------------------------------------------------------
    # Tests
    # ----------------------------------------------------------

    @no_retry
    def test_hoot_efactusv_ai_chat_theme(self):
        self._run_hoot('1366x768', '&preset=desktop')

    @no_retry
    def test_hoot_efactusv_ai_chat_theme_on_a_phone(self):
        self._run_hoot('320x640')

    @no_retry
    def test_hoot_efactusv_ai_chat_theme_in_a_low_window(self):
        self._run_hoot('568x320')

    @no_retry
    def test_hoot_efactusv_ai_chat_theme_in_a_low_desktop_window(self):
        self._run_hoot('1366x450', '&preset=desktop')

    @no_retry
    def test_hoot_efactusv_ai_chat_theme_just_above_a_low_window(self):
        self._run_hoot('320x500')
