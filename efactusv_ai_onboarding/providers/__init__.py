from odoo.addons.muk_ai.providers import REGISTRY

from .ollama import OllamaProvider
from .openai_hosted import HostedOpenAIProvider

REGISTRY[OllamaProvider.name] = OllamaProvider
REGISTRY[HostedOpenAIProvider.name] = HostedOpenAIProvider
