import logging
import secrets
import threading

import requests
from markupsafe import Markup

from odoo import api, models, tools


_logger = logging.getLogger(__name__)

_ONBOARDING_TERMS = (
    "implementación",
    "implementacion",
    "implementar",
    "levantamiento",
    "cliente nuevo",
    "empecemos desde cero",
)

_ONBOARDING_WELCOME = Markup(
    """<p>¡Hola! Soy <strong>OdooClaw · Consultor eFactuSV</strong>. """
    "Antes de configurar o crear datos, haré un levantamiento funcional breve.</p>"
    "<ol>"
    "<li>¿Cuál es la razón social, nombre comercial, NIT, NRC y giro de la empresa?</li>"
    "<li>¿Qué productos o servicios vende y por cuáles canales?</li>"
    "<li>¿Cuántas sucursales, almacenes, ubicaciones, rutas o puntos de venta maneja?</li>"
    "<li>¿Qué procesos desea priorizar: ventas, compras, inventario, fabricación, "
    "contabilidad o DTE?</li>"
    "<li>¿Tiene archivos para importar contactos, productos, existencias o saldos iniciales?</li>"
    "</ol>"
    "<p>Puede responder este primer bloque en sus propias palabras. No modificaré "
    "Odoo sin mostrarle antes una vista previa y pedirle aprobación.</p>"
)


class MailThread(models.AbstractModel):
    """Compatibility bridge for the token-aware OdooClaw gateway.

    The current ``mail_bot_odooclaw`` sender predates the gateway's mandatory
    per-message reply token.  Keep the upstream behavior intact and emit the
    token-aware payload expected by newer gateways until both repositories are
    upgraded together.
    """

    _inherit = "mail.thread"

    @api.returns("mail.message", lambda value: value.id)
    def message_post(self, **kwargs):
        message = super().message_post(**kwargs)
        bot_user = self.env.ref(
            "mail_bot_odooclaw.odooclaw_bot", raise_if_not_found=False
        )
        if not bot_user or message.author_id == bot_user.partner_id:
            return message

        bot_partner_id = bot_user.partner_id.id
        is_mentioned = bot_partner_id in message.partner_ids.ids
        is_dm = False
        channel = self.env["discuss.channel"]
        if message.model == "discuss.channel":
            channel = channel.browse(message.res_id)
            is_dm = (
                channel.channel_type == "chat"
                and bot_partner_id
                in channel.channel_member_ids.mapped("partner_id").ids
            )
        if not (is_mentioned or is_dm):
            return message

        body_text = tools.html2plaintext(message.body)
        if is_dm and any(term in body_text.lower() for term in _ONBOARDING_TERMS):
            channel.with_user(bot_user).message_post(
                body=_ONBOARDING_WELCOME,
                author_id=bot_user.partner_id.id,
                message_type="comment",
            )
            bot_member = channel.channel_member_ids.filtered(
                lambda member: member.partner_id.id == bot_partner_id
            )
            if bot_member:
                bot_member.sudo()._notify_typing(is_typing=False)
            return message

        payload = {
            "message_id": message.id,
            "model": message.model,
            "res_id": message.res_id,
            "reply_model": message.model,
            "reply_res_id": message.res_id,
            "author_id": message.author_id.id,
            "author_user_id": message.author_id.user_ids[:1].id or False,
            "author_name": message.author_id.name,
            "body": body_text,
            "is_dm": is_dm,
            "company_id": self.env.company.id,
            "allowed_company_ids": self.env.context.get("allowed_company_ids", []),
            "reply_token": secrets.token_urlsafe(32),
        }
        if not is_dm and message.model == "discuss.channel":
            private_channel = self._resolve_private_reply_channel(
                message.author_id, bot_user.partner_id
            )
            payload.update(
                reply_model="discuss.channel", reply_res_id=private_channel.id
            )

        webhook_url = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(
                "odooclaw.webhook_url", "http://127.0.0.1:18790/webhook/odoo"
            )
        )

        def send_token_aware_webhook(url, data):
            try:
                response = requests.post(url, json=data, timeout=5)
                response.raise_for_status()
            except requests.RequestException as error:
                _logger.error("Token-aware OdooClaw webhook failed: %s", error)

        threading.Thread(
            target=send_token_aware_webhook,
            args=(webhook_url, payload),
            daemon=True,
        ).start()
        return message
