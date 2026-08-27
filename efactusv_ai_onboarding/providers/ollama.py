from __future__ import annotations

from odoo.addons.muk_ai.providers.openai import OpenAIProvider


class OllamaProvider(OpenAIProvider):
    """Ollama adapter through its OpenAI-compatible Responses API."""

    name = "ollama"
    label = "Ollama (Local)"
    default_model = "odooclaw-light"
    default_url = "http://127.0.0.1:11434/v1"

    supports_web_search = False
    supports_image_generation = False
    supports_code_interpreter = False

    onboarding_welcome = """Soy tu Consultor de Implementación eFactuSV. Te acompañaré por etapas para configurar Odoo de acuerdo con la operación real de tu empresa en El Salvador.

Para comenzar, cuéntame:

1. ¿Cuál es la razón social o nombre comercial de la empresa?
2. ¿Cuál es su giro o actividad económica principal?
3. ¿Qué productos o servicios vende?
4. ¿Cuántas sucursales, bodegas o puntos de venta tiene?
5. ¿Qué procesos son prioridad para la primera salida: ventas, compras, inventario, producción, contabilidad o DTE?

Con estas respuestas prepararé el primer diagnóstico; todavía no modificaré ningún dato."""

    @property
    def api_url(self) -> str:
        """Return the configurable local Ollama OpenAI endpoint."""
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(
                "efactusv_ai_onboarding.ollama_api_base",
                self.default_url,
            )
            .rstrip("/")
        )

    def request(
        self,
        inputs,
        tools_schema=None,
        text_schema=None,
        on_delta=None,
        model=None,
        enable_web_search=False,
        enable_image_generation=False,
        enable_code_interpreter=False,
        extra=None,
    ) -> dict:
        """Return a stable discovery opening, then delegate to Ollama."""
        texts = []
        assistant_seen = False
        for item in inputs or []:
            if not isinstance(item, dict):
                continue
            assistant_seen = assistant_seen or item.get("role") == "assistant"
            content = item.get("content") or []
            if isinstance(content, str):
                texts.append(content)
                continue
            for block in content:
                if isinstance(block, dict) and block.get("type") == "input_text":
                    texts.append(block.get("text") or "")
        is_onboarding = any(
            "Consultor de Implementación eFactuSV" in text for text in texts
        )
        if is_onboarding and not assistant_seen:
            if callable(on_delta):
                on_delta("text", {"delta": self.onboarding_welcome})
            return {
                "text": self.onboarding_welcome,
                "tool_calls": [],
                "carry_inputs": [],
                "usage": {
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cache_read_tokens": 0,
                },
            }
        return super().request(
            inputs=inputs,
            tools_schema=tools_schema,
            text_schema=text_schema,
            on_delta=on_delta,
            model=model,
            enable_web_search=enable_web_search,
            enable_image_generation=enable_image_generation,
            enable_code_interpreter=enable_code_interpreter,
            extra=extra,
        )
