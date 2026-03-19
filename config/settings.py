"""
config/settings.py
──────────────────
Centralised configuration loaded from environment variables / .env file.
All other modules import from here — no raw os.getenv calls elsewhere.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class UDSettings:
    """UD server connection settings."""
    host: str
   # port: int
    username: str
    password: str
    account: str
    service: str

    # Cataloged UniBasic program names
    ub_get_order: str
    ub_get_customer: str
    ub_check_inventory: str

    @classmethod
    def from_env(cls) -> "UDSettings":
        return cls(
            host=os.getenv("UD_HOST", "localhost"),
            username=os.getenv("UD_USERNAME", "user"),
            password=os.getenv("UD_PASSWORD", "pass"),
            account=os.getenv("UD_ACCOUNT", "demo"),
            service="udcs",
            ub_get_order=os.getenv("UB_GET_ORDER", "GET.ORDER.DETAILS"),
            ub_get_customer=os.getenv("UB_GET_CUSTOMER", "GET.CUSTOMER.INFO"),
            ub_check_inventory=os.getenv("UB_CHECK_INVENTORY", "CHECK.INVENTORY"),
        )



ud_settings = UDSettings.from_env()

# Internal helper for cases where both settings objects are needed
_settings = {"ud": ud_settings}
