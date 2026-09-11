import logging
import secrets
import threading

import requests

from odoo import api, models, tools


_logger = logging.getLogger(__name__)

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
