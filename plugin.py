from pathlib import Path
from typing import List, Dict, Any, Optional

from app.core.i18n import N_
from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.core.payment_methods import PaymentMethodRule
from app.core.plugins import BasePlugin

_CHECKOUT_BUTTON_TEMPLATE_PATH = Path(__file__).resolve().parent / "templates" / "checkout_button.html"
_STOREFRONT_SCRIPTS = ["google_pay/templates/checkout_gateway.jinja2"]


class GooglePayPlugin(BasePlugin):
    """Google Pay button. Payments are processed by Stripe Checkout (the Stripe plugin must be enabled
    and Google Pay active in the Stripe dashboard): Stripe tokenizes the wallet and charges it in the
    customer's currency, so no separate Google Pay gateway integration is needed."""

    id = "google_pay"
    name = "Google Pay"
    version = "1.2.0"
    description = "Google Pay button, processed through Stripe Checkout (requires the Stripe plugin)."
    author = "ZenShop Team"
    provides_payment_method = True

    def get_checkout_gateway(self) -> Dict[str, Any]:
        """The Google Pay button of the storefront checkout (the flow is registered by checkout_gateway.jinja2)."""
        return {
            "id": self.id,
            "name": "Google Pay",
            "slot": "secondary",
            "button_html": _CHECKOUT_BUTTON_TEMPLATE_PATH.read_text(encoding="utf-8") if _CHECKOUT_BUTTON_TEMPLATE_PATH.exists() else "",
        }

    def get_storefront_scripts(self) -> List[str]:
        return list(_STOREFRONT_SCRIPTS)

    def get_storefront_hooks(self) -> Dict[str, List[str]]:
        return {"storefront_scripts": list(_STOREFRONT_SCRIPTS)}

    def get_extra_settings_schema(self) -> List[Dict[str, Any]]:
        # Credentials live in the Stripe plugin: Google Pay is a wallet inside Stripe Checkout.
        return []

    def get_custom_layout_widgets(self) -> List[Dict[str, Any]]:
        return [
            {
                "type": "plugin_widget",
                "plugin_id": "google_pay",
                "widget_id": "google_pay_button_widget",
                "title": N_("Google Pay Button"),
                "description": N_("Displays a Google Pay checkout button"),
                "icon": "ti ti-brand-google",
                "grapesjs_block": {
                    "id": "zenshop-plugin-google-pay",
                    "label": N_("Google Pay Button"),
                    "category": "ZenShop Widgets",
                    "content": """
                        <div class="zenshop-dynamic-widget w-full my-4" data-widget="plugin-widget" data-zenshop-widget="plugin-widget" data-plugin="google_pay" data-widget-id="google_pay_button_widget">
                            <button type="button" data-gateway="google_pay" class="w-full py-3.5 bg-black text-white font-black text-sm hover:bg-slate-800 shadow-lg shadow-black/20 flex items-center justify-center gap-2 rounded-md transition-all active:scale-[0.98] zenshop-google-pay-btn" style="background-color: #000000 !important; color: #ffffff !important;">
                                <i class="ti ti-brand-google text-xl" style="color: #ffffff !important;"></i>
                                <span style="color: #ffffff !important;">Google Pay</span>
                            </button>
                        </div>
                    """,
                    "attributes": {"class": "gjs-block-custom"},
                },
            }
        ]

    def get_payment_method_rules(self) -> List[PaymentMethodRule]:
        """Google Pay orders require a verified server-side capture flow before placement."""
        return [PaymentMethodRule(aliases=("google pay", "google_pay", "gpay"), match_substring=True, requires_verified_capture=True)]

    def on_enable(self, session: Session) -> None:
        pass
