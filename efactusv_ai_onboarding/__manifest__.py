{
    "name": "eFactuSV AI Implementation Onboarding",
    "summary": "Instala y configura el asistente de implementación Odoo para El Salvador",
    "description": """
eFactuSV AI Implementation Onboarding
=====================================

Instalador reproducible del entorno funcional inicial: aplicaciones de negocio,
localización fiscal salvadoreña, DTE, MuK AI/MCP y OdooClaw. Incluye
un proveedor Ollama local y un consultor integral con aprobación de escrituras.
    """,
    "version": "18.0.1.3.0",
    "category": "Productivity",
    "author": "eFactuSV",
    "website": "https://efactusv.com",
    "license": "LGPL-3",
    "depends": [
        "crm",
        "sale_management",
        "purchase_stock",
        "mrp",
        "project",
        "muk_ai_skills",
        "muk_mcp_access",
        "mail_bot_odooclaw",
        "l10n_sv_edi_purchase",
        "l10n_sv_edi_dte_send",
        "l10n_sv_edi_tax_book",
    ],
    "data": [
        "data/provider.xml",
        "data/mcp_access.xml",
        "data/agents.xml",
        "data/skills.xml",
        "data/defaults.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
}
