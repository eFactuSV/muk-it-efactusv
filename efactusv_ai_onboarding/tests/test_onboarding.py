from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAIOnboarding(TransactionCase):
    def test_local_provider_and_defaults(self):
        provider = self.env.ref("efactusv_ai_onboarding.provider_ollama")
        model = self.env.ref("efactusv_ai_onboarding.model_odooclaw_light")
        agent = self.env.ref("efactusv_ai_onboarding.agent_implementation_lead")

        self.assertEqual(provider.name, "ollama")
        self.assertEqual(provider.default_model_id, model)
        self.assertEqual(model.technical_name, "odooclaw-light")
        self.assertEqual(model.context_window, 16384)
        self.assertEqual(self.env.company.default_ai_provider_id, provider)
        self.assertEqual(self.env.company.default_ai_agent_id, agent)
        self.assertEqual(agent.approval_mode, "ask")

    def test_ollama_endpoint_is_configurable(self):
        provider = self.env.ref("efactusv_ai_onboarding.provider_ollama")
        client = provider._get_client()
        self.assertEqual(client.api_url, "http://127.0.0.1:11434/v1")

        self.env["ir.config_parameter"].sudo().set_param(
            "efactusv_ai_onboarding.ollama_api_base",
            "http://ollama.test:11434/v1/",
        )
        self.assertEqual(client.api_url, "http://ollama.test:11434/v1")

    def test_first_onboarding_turn_is_stable(self):
        provider = self.env.ref("efactusv_ai_onboarding.provider_ollama")
        result = provider._get_client().request(
            inputs=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "Eres el Consultor de Implementación eFactuSV.",
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": "Quiero implementar Odoo desde cero.",
                        }
                    ],
                },
            ],
        )
        self.assertIn("razón social", result["text"])
        self.assertIn("giro", result["text"])
        self.assertIn("sucursales", result["text"])
        self.assertEqual(result["tool_calls"], [])

    def test_specialists_are_safe_and_available(self):
        xmlids = (
            "agent_implementation_lead",
            "agent_master_data",
            "agent_operations",
            "agent_accounting_sv",
        )
        agents = self.env["muk_ai.agent"].browse(
            [self.env.ref(f"efactusv_ai_onboarding.{xmlid}").id for xmlid in xmlids]
        )
        self.assertTrue(all(agents.mapped("active")))
        self.assertTrue(all(agents.mapped("allow_handoff")))
        self.assertEqual(set(agents.mapped("approval_mode")), {"ask"})
