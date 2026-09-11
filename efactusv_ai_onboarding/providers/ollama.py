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

    @classmethod
    def _compact_tool_schema(cls, value):
        """Keep the full schema contract, with short descriptions for small models.

        Long examples compete with the actual user request in OdooClaw Light.
        Copy recursively so MuK's cached schema and validation stay untouched.
        """
        if isinstance(value, list):
            return [cls._compact_tool_schema(item) for item in value]
        if not isinstance(value, dict):
            return value
        result = {}
        for key, item in value.items():
            if key == 'description' and isinstance(item, str):
                result[key] = item.split('\n', 1)[0].split('Example', 1)[0][:180]
            else:
                result[key] = cls._compact_tool_schema(item)
        return result

    def _invoke(self, body, on_delta):
        if body.get('model', '').split(':', 1)[0] == 'odooclaw-light':
            body = {
                **body,
                'temperature': 0,
                'tools': self._compact_tool_schema(body.get('tools', [])),
            }
        return super()._invoke(body, on_delta)
