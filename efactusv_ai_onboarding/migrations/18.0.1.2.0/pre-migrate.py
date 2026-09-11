def migrate(cr, version):
    # Keep historical agent references when their XML definitions are removed.
    # Archived agents remain available on old events, but not in the selector.
    cr.execute("""
        UPDATE ir_model_data SET noupdate = TRUE
        WHERE module = 'efactusv_ai_onboarding'
          AND name IN ('agent_master_data', 'agent_operations', 'agent_accounting_sv')
    """)

    # Business access must survive removal of the former optional application.
    # Preserve its restrictions and domains; do not inherit builder write access
    # to views, fields, models, automation or security configuration.
    cr.execute("""
        UPDATE ir_model_data SET module = 'efactusv_ai_onboarding'
        WHERE module = 'efactusv_ai_builder'
          AND model = 'muk_mcp_access.model'
          AND name IN ('mcp_access_res_partner', 'mcp_access_res_users',
                       'mcp_access_res_company', 'mcp_access_account_move',
                       'mcp_access_ir_actions_act_window',
                       'mcp_access_ir_actions_report', 'mcp_access_ir_ui_menu')
    """)
    cr.execute("""
        UPDATE muk_mcp_access_model SET allow_write = FALSE
        WHERE id IN (
            SELECT res_id FROM ir_model_data
            WHERE module = 'efactusv_ai_onboarding'
              AND model = 'muk_mcp_access.model'
              AND name IN ('mcp_access_ir_actions_act_window',
                           'mcp_access_ir_actions_report', 'mcp_access_ir_ui_menu')
        )
    """)
