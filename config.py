"""Google Pay settings of the store (plugin fields in ``extra_settings``) and the public view the browser needs."""

import re
from dataclasses import dataclass
from typing import Any, List, Mapping, Tuple

ALL_NETWORKS = ("AMEX", "DISCOVER", "INTERAC", "JCB", "MASTERCARD", "VISA")
DEFAULT_NETWORKS = ("MASTERCARD", "VISA", "AMEX")
AUTH_METHODS = ("PAN_ONLY", "CRYPTOGRAM_3DS")
_MERCHANT_ID = re.compile(r"^[A-Za-z0-9]{12,18}$")  # Google: "The merchantID can have 12-18 characters."


@dataclass(frozen=True)
class GooglePayConfig:
    production: bool = False
    merchant_id: str = ""
    merchant_name: str = ""
    processor: str = ""  # "" = the first enabled processor that supports Google Pay
    networks: Tuple[str, ...] = DEFAULT_NETWORKS

    @property
    def environment(self) -> str:
        return "PRODUCTION" if self.production else "TEST"

    @property
    def ready(self) -> bool:
        """PRODUCTION needs a valid Google merchant ID; TEST works without one."""
        return not self.production or bool(_MERCHANT_ID.match(self.merchant_id))

    def public(self) -> dict:
        return {
            "environment": self.environment, "merchant_id": self.merchant_id if self.production else "",
            "merchant_name": self.merchant_name, "processor": self.processor,
            "networks": list(self.networks), "auth_methods": list(AUTH_METHODS), "ready": self.ready,
        }


def _flag(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in ("1", "true", "yes", "on")
    return bool(value)


def _networks(value: Any) -> Tuple[str, ...]:
    items: List[str] = [v.strip().upper() for v in str(value or "").split(",") if v.strip()]
    chosen = tuple(dict.fromkeys(n for n in items if n in ALL_NETWORKS))
    return chosen or DEFAULT_NETWORKS


def google_pay_config(extra: Mapping[str, Any]) -> GooglePayConfig:
    return GooglePayConfig(
        production=_flag(extra.get("google_pay_production")),
        merchant_id=str(extra.get("google_pay_merchant_id") or "").strip(),
        merchant_name=str(extra.get("google_pay_merchant_name") or "").strip()[:100],
        processor=str(extra.get("google_pay_processor") or "").strip().lower()[:64],
        networks=_networks(extra.get("google_pay_networks")),
    )
