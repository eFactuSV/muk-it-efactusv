from unittest.mock import patch

import requests

from odoo.exceptions import UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAiMeter(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.params = cls.env["ir.config_parameter"].sudo()
        cls.params.set_param("efactusv_ai_meter.base_url", "https://interno.test")
        cls.params.set_param("efactusv_ai_meter.token", "secreto")
        cls.provider = cls.env.ref("muk_ai.provider_openai")
        cls.provider.sudo().write({"api_key": "test-key"})

    def test_unconfigured_meter_stays_quiet(self):
        self.params.set_param("efactusv_ai_meter.token", "")
        self.assertFalse(self.env["efactusv.ai.meter"].configured())
        self.params.set_param("efactusv_ai_meter.token", "secreto")

    def test_reserve_blocks_when_the_week_is_spent(self):
        def respond(*args, **kwargs):
            response = requests.Response()
            response.status_code = 200
            response._content = (
                b'{"ok": true, "allowed": false, "reason": "exhausted",'
                b' "buy_url": "https://efactusv.com/my/ai-credits"}'
            )
            return response

        with patch.object(requests, "post", side_effect=respond):
            with self.assertRaises(UserError) as caught:
                self.provider._request_responses(inputs=[])
        self.assertIn("crédito de IA", str(caught.exception))

    def test_settle_sends_normalized_usage(self):
        calls = []

        def respond(*args, **kwargs):
            calls.append(kwargs.get("json") or {})
            response = requests.Response()
            response.status_code = 200
            if kwargs["json"].get("request_id") and "model" in kwargs["json"] and "input_tokens" not in kwargs["json"]:
                response._content = b'{"ok": true, "allowed": true}'
            else:
                response._content = b'{"ok": true, "state": "settled"}'
            return response

        payload = {
            "text": "listo",
            "usage": {
                "input_tokens": 100,
                "output_tokens": 20,
                "cache_read_tokens": 5,
                "cache_write_tokens": 0,
            },
        }
        with (
            patch.object(requests, "post", side_effect=respond),
            patch(
                "odoo.addons.muk_ai.models.provider.AIProvider._request_responses",
                return_value=payload,
            ),
        ):
            result = self.provider._request_responses(inputs=[], model="gpt-5.6-luna")
        self.assertEqual(result["text"], "listo")
        settled = calls[-1]
        self.assertEqual(settled["input_tokens"], 100)
        self.assertEqual(settled["output_tokens"], 20)
        self.assertEqual(settled["cache_read_tokens"], 5)
        self.assertTrue(calls[0]["request_id"])

    def test_failed_round_releases_the_hold(self):
        calls = []

        def respond(*args, **kwargs):
            calls.append(kwargs["json"])
            response = requests.Response()
            response.status_code = 200
            response._content = b'{"ok": true, "allowed": true, "state": "released"}'
            return response

        with (
            patch.object(requests, "post", side_effect=respond),
            patch(
                "odoo.addons.muk_ai.models.provider.AIProvider._request_responses",
                side_effect=UserError("falló el modelo"),
            ),
        ):
            with self.assertRaises(UserError):
                self.provider._request_responses(inputs=[])
        self.assertEqual(len(calls), 2)
        self.assertNotIn("input_tokens", calls[1])
