from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from odoo.addons.muk_ai.providers.openai import OpenAIProvider


@tagged('post_install', '-at_install')
class TestAIOnboarding(TransactionCase):
    def test_local_provider_and_defaults(self):
        provider = self.env.ref('efactusv_ai_onboarding.provider_ollama')
        model = self.env.ref('efactusv_ai_onboarding.model_odooclaw_light')
        luna = self.env.ref('muk_ai.provider_openai')
        luna_model = self.env.ref('efactusv_ai_onboarding.model_luna')
        agent = self.env.ref('efactusv_ai_onboarding.agent_implementation_lead')
        self.assertEqual(provider.name, 'ollama')
        self.assertEqual(provider.default_chat_model_id, model)
        self.assertEqual(model.technical_name, 'odooclaw-light')
        self.assertEqual(model.context_window, 16384)
        self.assertEqual(self.env.company.default_ai_provider_id, luna)
        self.assertEqual(luna.default_chat_model_id, luna_model)
        self.assertEqual(luna_model.technical_name, 'us.openai.gpt-5.6-luna')
        self.assertEqual(luna_model.reasoning_effort_default, 'low')
        self.assertEqual(agent.model_id, luna_model)
        self.assertEqual(agent.reasoning_effort, 'low')
        self.assertEqual(self.env.company.default_ai_agent_id, agent)
        self.assertEqual(agent.approval_mode, 'ask')

    def test_ollama_endpoint_is_configurable(self):
        client = self.env.ref('efactusv_ai_onboarding.provider_ollama')._get_client()
        self.env['ir.config_parameter'].sudo().set_param(
            'efactusv_ai_onboarding.ollama_api_base', 'http://ollama.test:11434/v1/',
        )
        self.assertEqual(client.api_url, 'http://ollama.test:11434/v1')

    def test_luna_endpoint_is_configurable(self):
        client = self.env.ref('muk_ai.provider_openai')._get_client()
        self.assertEqual(
            client.api_url,
            'https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1',
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'efactusv_ai_onboarding.openai_api_base',
            'https://api.openai.com/v1/',
        )
        self.assertEqual(client.api_url, 'https://api.openai.com/v1')
        self.env['ir.config_parameter'].sudo().set_param(
            'efactusv_ai_onboarding.openai_model',
            'gpt-5.6-luna',
        )
        provider = self.env.ref('muk_ai.provider_openai')
        provider.sudo().write({'api_key': 'test-key'})
        with patch.object(
            OpenAIProvider, "_invoke", return_value={"text": "ok"}
        ) as invoke:
            client.request(inputs=[], extra={"reasoning_effort": "low"})
        body = next(arg for arg in invoke.call_args.args if isinstance(arg, dict))
        self.assertEqual(body["model"], "gpt-5.6-luna")
        self.assertEqual(body["reasoning"]["effort"], "low")

    def test_first_message_reaches_model(self):
        client = self.env.ref('efactusv_ai_onboarding.provider_ollama')._get_client()
        for message in ('hols', 'Quiero implementar Odoo', 'Genera el libro de IVA'):
            inputs = [
                {'role': 'system', 'content': 'Eres el Consultor de Implementación eFactuSV.'},
                {'role': 'user', 'content': message},
            ]
            expected = {'text': 'Respuesta del modelo', 'tool_calls': []}
            with self.subTest(message=message), patch.object(
                OpenAIProvider, '_invoke', return_value=expected,
            ) as invoke:
                self.assertEqual(client.request(inputs=inputs), expected)
                self.assertEqual(invoke.call_args.args[0]['input'], inputs)

    def test_only_one_active_onboarding_agent(self):
        data = self.env['ir.model.data'].search([
            ('module', '=', 'efactusv_ai_onboarding'), ('model', '=', 'muk_ai.agent'),
        ])
        agents = self.env['muk_ai.agent'].browse(data.mapped('res_id')).exists()
        lead = self.env.ref('efactusv_ai_onboarding.agent_implementation_lead')
        self.assertEqual(agents.filtered('active'), lead)
        self.assertTrue(lead.allow_handoff)
        self.assertEqual(len(lead.suggestions), 10)
        self.assertEqual(self.env.ref('efactusv_ai_onboarding.skill_implementation_sv').agent_ids, lead)
        for name in ('export_records', 'print_report', 'create_records', 'call_method', 'list_models'):
            self.assertIn(name, lead.tool_filter)
        self.assertNotIn('switch_agent', lead.tool_filter)

    def test_prompt_uses_current_user_company_and_approval(self):
        lead = self.env.ref('efactusv_ai_onboarding.agent_implementation_lead')
        other = self.env['res.company'].create({'name': 'Empresa de prueba del consultor'})
        for company in (self.env.company, other):
            session = self.env['muk_ai.session'].with_company(company).create({'name': 'Prueba de contexto', 'agent_id': lead.id})
            session = session.with_company(company)
            prompt = session._effective_system_prompt()
            self.assertIn(company.name, prompt)
            self.assertIn(self.env.user.name, prompt)
            self.assertIn('Modo de aprobación: ask', prompt)
            self.assertNotIn('{{', prompt)
            session.override_approval_mode = 'off'
            self.assertIn('Modo de aprobación: off', session._effective_system_prompt())

    def test_light_schema_compaction_preserves_contract_and_streaming(self):
        from copy import deepcopy

        client = self.env.ref('efactusv_ai_onboarding.provider_ollama')._get_client()
        schema = {
            'name': 'search_count', 'type': 'function',
            'description': 'Count matching records.\nExamples that distract.',
            'parameters': {'type': 'object', 'required': ['model'], 'properties': {
                'model': {'type': 'string', 'enum': ['res.partner']},
                'examples': {'type': 'array', 'items': {'type': 'string'}},
                'limit': {'type': 'integer', 'minimum': 1, 'maximum': 100},
            }},
        }
        original = deepcopy(schema)
        callback = lambda *args: None
        for model in ('odooclaw-light', 'odooclaw-light:latest', 'another-model'):
            body = {'model': model, 'tools': [schema]}
            with patch.object(OpenAIProvider, '_invoke', return_value={}) as invoke:
                client._invoke(body, callback)
                sent, stream = invoke.call_args.args
                self.assertIs(stream, callback)
                self.assertEqual(sent['tools'][0]['parameters'], schema['parameters'])
                if model.startswith('odooclaw-light'):
                    self.assertEqual(sent['temperature'], 0)
                    self.assertNotIn('Examples', sent['tools'][0]['description'])
                else:
                    self.assertIs(sent, body)
            self.assertEqual(schema, original)

    def test_business_access_is_independent_and_preserves_restrictions(self):
        access = self.env['muk_mcp_access.model']
        partner = access.search([('model_name', '=', 'res.partner')])
        self.assertTrue(partner)
        partner.write({'allow_write': False, 'domain': "[('id', '=', 0)]"})
        access._setup_consultant_access()
        self.assertEqual(access.search_count([('model_name', '=', 'res.partner')]), 1)
        self.assertFalse(partner.allow_write)
        self.assertEqual(partner.domain, "[('id', '=', 0)]")
        # A missing entry gets the module default; existing policies above survive.
        access.search([('model_name', '=', 'product.template')]).unlink()
        access._setup_consultant_access()
        self.assertTrue(access._is_model_allowed('product.template', 'read'))
        self.assertTrue(access._is_model_allowed('product.template', 'write'))
        self.assertFalse(access._is_model_allowed('ir.actions.report', 'write'))

    def test_tax_book_suggestion_has_installed_report_and_access(self):
        # The advertised workflow must exist on a fresh install, not depend on
        # an unrelated module that happened to be installed in the demo DB.
        report = self.env.ref('l10n_sv_edi_tax_book.action_report_sv_iva_book')
        self.assertEqual(report.model, 'sv.iva.book')
        self.assertIn(report.model, self.env)
        access = self.env['muk_mcp_access.model']
        self.assertTrue(access._is_model_allowed(report.model, 'read'))
        self.assertTrue(access._is_model_allowed(report.model, 'write'))
        self.assertTrue(access._is_model_allowed('sv.iva.book.line', 'read'))

    def test_migration_preserves_chat_and_redirects_specialists(self):
        import runpy
        from pathlib import Path

        lead = self.env.ref('efactusv_ai_onboarding.agent_implementation_lead')
        data = self.env['ir.model.data']
        old = self.env.ref('efactusv_ai_onboarding.agent_master_data', raise_if_not_found=False)
        if not old:
            old = self.env['muk_ai.agent'].create({'name': 'Anterior'})
            data.create({'module': 'efactusv_ai_onboarding', 'name': 'agent_master_data',
                         'model': 'muk_ai.agent', 'res_id': old.id, 'noupdate': True})
        old.write({'active': True, 'allow_handoff': True})
        space = self.env['muk_ai.space'].create({'name': 'Espacio anterior', 'agent_id': old.id})
        conversation = [{'role': 'user', 'content': 'Historial conservado'}]
        session = self.env['muk_ai.session'].create({
            'name': 'Migración de especialista', 'agent_id': old.id,
            'conversation': conversation,
        })
        company = self.env['res.company'].create({'name': 'Migración', 'default_ai_agent_id': old.id})
        migrate = runpy.run_path(str(Path(__file__).parents[1] / 'migrations/18.0.1.2.0/post-migrate.py'))['migrate']
        migrate(self.env.cr, '18.0.1.1.0')
        self.env.invalidate_all()
        self.assertEqual(session.agent_id, lead)
        self.assertEqual(session.conversation, conversation)
        self.assertEqual(company.default_ai_agent_id, lead)
        self.assertEqual(space.agent_id, lead)
        self.assertFalse(old.active)
        self.assertFalse(old.allow_handoff)
        migrate(self.env.cr, '18.0.1.1.0')
        self.assertEqual(session.agent_id, lead)
