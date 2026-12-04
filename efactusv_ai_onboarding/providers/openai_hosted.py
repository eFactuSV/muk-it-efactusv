from __future__ import annotations

from odoo.addons.muk_ai.providers.openai import OpenAIProvider

BEDROCK_LUNA_URL = "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"


class HostedOpenAIProvider(OpenAIProvider):
    """OpenAI Responses API pointed at Bedrock or at api.openai.com.

    The adapter stays the same. Hosting is two system parameters.
    """

    name = "openai"

    def _is_saas_luna(self) -> bool:
        technical = self.provider.default_model_id.technical_name or ""
        return technical in {"us.openai.gpt-5.6-luna", "gpt-5.6-luna"}

    @property
    def api_url(self) -> str:
        if not self._is_saas_luna():
            return super().api_url
        configured = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("efactusv_ai_onboarding.openai_api_base")
            or BEDROCK_LUNA_URL
        )
        return configured.strip().rstrip("/")

    @staticmethod
    def _supports_reasoning(model: str) -> bool:
        """Bedrock ids look like ``us.openai.gpt-5.6-luna``, not ``gpt-5``."""
        if "gpt-5" in (model or ""):
            return True
        return OpenAIProvider._supports_reasoning(model)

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
        technical = (model or self.provider.default_model_id.technical_name or "").strip()
        configured = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("efactusv_ai_onboarding.openai_model")
            or ""
        ).strip()
        if configured and technical in {"us.openai.gpt-5.6-luna", "gpt-5.6-luna"}:
            model = configured
        return super().request(
            inputs,
            tools_schema=tools_schema,
            text_schema=text_schema,
            on_delta=on_delta,
            model=model,
            enable_web_search=enable_web_search,
            enable_image_generation=enable_image_generation,
            enable_code_interpreter=enable_code_interpreter,
            extra=extra,
        )
