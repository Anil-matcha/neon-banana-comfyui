"""Neon Banana branded nodes backed by Muapi's live Nano Banana Pro routes."""

from .nano_banana_nodes import NeonBananaApiKey, NeonBananaProGenerate, NeonBananaProEdit

NODE_CLASS_MAPPINGS = {
    "NeonBananaApiKey": NeonBananaApiKey,
    "NeonBananaProGenerate": NeonBananaProGenerate,
    "NeonBananaProEdit": NeonBananaProEdit,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NeonBananaApiKey": "Neon Banana API Key",
    "NeonBananaProGenerate": "Neon Banana Pro Generate",
    "NeonBananaProEdit": "Neon Banana Pro Edit",
}
