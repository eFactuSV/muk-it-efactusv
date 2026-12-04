from __future__ import annotations

import uuid

from odoo import models
from odoo.exceptions import UserError


class AIProvider(models.Model):
    _inherit = "muk_ai.provider"

    def _request_responses(
        self,
        inputs,
        tools_schema=None,
        text_schema=None,
        on_delta=None,
        model=None,
        enable_web_search=False,
        enable_image_generation=False,
        enable_code_interpreter=False,
        cache_key=None,
        reasoning_effort=None,
    ):
        """Reserva crédito antes de cada ronda y cierra con el uso real.

        Sin URL o sin token el asistente sigue como siempre. Así una
        instalación que no es el SaaS no queda bloqueada.
        """
        meter = self.env["efactusv.ai.meter"]
        if not meter.configured():
            return super()._request_responses(
                inputs,
                tools_schema=tools_schema,
                text_schema=text_schema,
                on_delta=on_delta,
                model=model,
                enable_web_search=enable_web_search,
                enable_image_generation=enable_image_generation,
                enable_code_interpreter=enable_code_interpreter,
                cache_key=cache_key,
                reasoning_effort=reasoning_effort,
            )
        request_id = str(uuid.uuid4())
        model_name = meter.reported_model(self, self._resolve_model_name(model))
        decision = meter.reserve(self.name, model_name, request_id)
        if not decision["allowed"]:
            raise UserError(decision["message"])
        try:
            payload = super()._request_responses(
                inputs,
                tools_schema=tools_schema,
                text_schema=text_schema,
                on_delta=on_delta,
                model=model,
                enable_web_search=enable_web_search,
                enable_image_generation=enable_image_generation,
                enable_code_interpreter=enable_code_interpreter,
                cache_key=cache_key,
                reasoning_effort=reasoning_effort,
            )
        except Exception:
            meter.release(request_id)
            raise
        usage = (payload or {}).get("usage") or {}
        meter.settle(request_id, self.name, model_name, usage)
        return payload
