"""Short profile keys used in roster names."""
from .interfaces import MODELS

PROFILES = {
    **MODELS,
    "t": ("qwen3:4b-instruct-2507-q4_K_M",
          "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
}
NAMES = {"q":"Qwen2.5-Coder 1.5B", "g":"Granite 4.0 Micro", "t":"Qwen3 4B Instruct 2507"}
