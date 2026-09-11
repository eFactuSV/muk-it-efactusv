from odoo import api, models


# Explicit business scope. ORM ACLs, record rules and MuK approvals still apply.
CONSULTANT_READ_MODELS = (
    'res.company', 'res.users', 'res.country', 'res.country.state',
    'res.currency', 'ir.actions.act_window', 'ir.actions.report', 'ir.ui.menu',
    'ir.module.module', 'account.move.line', 'stock.quant',
    'sv.iva.book.line', 'sv.iva.document.class', 'sv.iva.document.type',
)
CONSULTANT_WRITE_MODELS = (
    'res.partner', 'product.template', 'product.product', 'product.category',
    'product.pricelist', 'product.pricelist.item', 'uom.uom', 'uom.category',
    'crm.lead', 'sale.order', 'sale.order.line', 'purchase.order',
    'purchase.order.line', 'stock.warehouse', 'stock.location', 'stock.picking',
    'stock.move', 'stock.rule', 'stock.route', 'stock.warehouse.orderpoint',
    'mrp.bom', 'mrp.bom.line', 'mrp.production', 'mrp.workcenter',
    'project.project', 'project.task', 'account.account', 'account.journal',
    'account.tax', 'account.fiscal.position', 'account.payment.term',
    'account.move', 'sv.iva.book',
)


class MCPAccessModel(models.Model):
    _inherit = 'muk_mcp_access.model'

    @api.model
    def _setup_consultant_access(self):
        """Seed missing business entries without widening configured policies."""
        for name in CONSULTANT_READ_MODELS + CONSULTANT_WRITE_MODELS:
            if name not in self.env:
                continue
            if self.with_context(active_test=False).search_count([('model_name', '=', name)]):
                continue
            record = self.create({
                'model_id': self.env['ir.model']._get_id(name),
                'allow_read': True,
                'allow_write': name in CONSULTANT_WRITE_MODELS,
            })
            self.env['ir.model.data'].create({
                'module': 'efactusv_ai_onboarding',
                'name': 'mcp_access_' + name.replace('.', '_'),
                'model': self._name,
                'res_id': record.id,
                'noupdate': True,
            })
