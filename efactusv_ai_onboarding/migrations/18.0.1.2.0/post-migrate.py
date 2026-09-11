from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    lead = env.ref('efactusv_ai_onboarding.agent_implementation_lead')
    old_agents = env['muk_ai.agent']
    for name in ('agent_master_data', 'agent_operations', 'agent_accounting_sv'):
        agent = env.ref(f'efactusv_ai_onboarding.{name}', raise_if_not_found=False)
        if agent:
            old_agents |= agent
    if not old_agents:
        return
    env['muk_ai.agent.suggestion'].search([
        ('agent_id', 'in', old_agents.ids),
    ]).write({'agent_id': lead.id})
    env['res.company'].search([
        ('default_ai_agent_id', 'in', old_agents.ids),
    ]).write({'default_ai_agent_id': lead.id})
    env['muk_ai.space'].search([
        ('agent_id', 'in', old_agents.ids),
    ]).write({'agent_id': lead.id})
    # Keep transcripts and pending actions intact. MuK refreshes the prompt on
    # an agent change; future turns use the consolidated consultant.
    env['muk_ai.session'].with_context(active_test=False).search([
        ('agent_id', 'in', old_agents.ids),
    ]).write({'agent_id': lead.id})
    old_agents.write({'active': False, 'allow_handoff': False})
