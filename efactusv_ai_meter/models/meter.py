from __future__ import annotations

import logging

import requests

from odoo import _, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class AiMeter(models.AbstractModel):
    """Cliente del libro de créditos que vive en el Odoo interno de eFactuSV."""

    _name = "efactusv.ai.meter"
    _description = "Medidor de créditos de IA"

    def configured(self) -> bool:
        base, token = self._config()
        return bool(base and token)

    def _config(self) -> tuple[str, str]:
        params = self.env["ir.config_parameter"].sudo()
        base = (params.get_param("efactusv_ai_meter.base_url") or "").strip().rstrip("/")
        token = (params.get_param("efactusv_ai_meter.token") or "").strip()
        return base, token

    def reported_model(self, provider, technical_name: str) -> str:
        """Nombre que viaja a la API cuando el alojamiento de Luna lo sustituye."""
        if provider.name != "openai":
            return technical_name
        luna_names = {"us.openai.gpt-5.6-luna", "gpt-5.6-luna"}
        default_name = provider.default_chat_model_id.technical_name or ""
        if technical_name not in luna_names and default_name not in luna_names:
            return technical_name
        override = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("efactusv_ai_onboarding.openai_model")
            or ""
        ).strip()
        return override or technical_name

    def reserve(self, provider_name: str, model_name: str, request_id: str) -> dict:
        data = self._post(
            "/efactusv/ai/reserve",
            {
                "request_id": request_id,
                "provider": provider_name,
                "model": model_name,
            },
        )
        if data.get("allowed"):
            return {"allowed": True, "message": ""}
        return {"allowed": False, "message": self._denial_message(data)}

    def settle(self, request_id: str, provider_name: str, model_name: str, usage: dict):
        usage = usage or {}
        try:
            self._post(
                "/efactusv/ai/settle",
                {
                    "request_id": request_id,
                    "provider": provider_name,
                    "model": model_name,
                    "input_tokens": int(usage.get("input_tokens") or 0),
                    "output_tokens": int(usage.get("output_tokens") or 0),
                    "cache_read_tokens": int(usage.get("cache_read_tokens") or 0),
                    "cache_write_tokens": int(usage.get("cache_write_tokens") or 0),
                },
            )
        except UserError:
            _logger.exception("No se pudo cerrar el crédito de IA %s", request_id)

    def release(self, request_id: str):
        try:
            self._post("/efactusv/ai/release", {"request_id": request_id})
        except UserError:
            _logger.exception("No se pudo liberar el crédito de IA %s", request_id)

    def _denial_message(self, data: dict) -> str:
        reason = data.get("reason")
        buy_url = data.get("buy_url") or ""
        if reason == "exhausted":
            return _(
                "Se acabó el crédito de IA de esta semana. "
                "Puedes comprar más en %(url)s",
                url=buy_url,
            )
        if reason == "no_rate":
            return _("Este modelo de IA no tiene una tarifa activa.")
        if reason == "suspended":
            return _("El servicio está suspendido y el asistente no puede usarse.")
        return _("No se pudo comprobar el crédito de IA. Inténtalo de nuevo.")

    def _post(self, path: str, payload: dict) -> dict:
        base, token = self._config()
        try:
            response = requests.post(
                f"{base}{path}",
                json=payload,
                headers={"Authorization": f"Bearer {token}"},
                timeout=10,
            )
            data = response.json()
        except (requests.RequestException, ValueError) as error:
            _logger.warning("Medidor de IA no respondió en %s", path)
            raise UserError(self._denial_message({})) from error
        if not isinstance(data, dict):
            raise UserError(self._denial_message({}))
        return data
