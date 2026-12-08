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
    """Google Pay with the Google Pay API: the wallet runs in the browser and its encrypted token is charged
    by any enabled payment plugin that processes Google Pay (core contract ``app.core.wallets``; e.g. the
    Stripe plugin 2.3+). The amount always comes from the server-side quote, VAT included."""

    id = "google_pay"
    name = "Google Pay"
    version = "2.0.1"
    description = "Google Pay button (Google Pay API). Charged by an enabled payment plugin that processes Google Pay tokens, such as Stripe."
    author = "ZenShop Team"
    provides_payment_method = True

    def get_api_router(self) -> Optional[APIRouter]:
        """GET /api/v1/plugins/google-pay/config: environment, merchant data and card networks."""
        from app.plugins.google_pay.router import router
        return router

    def get_storefront_csp_sources(self) -> Dict[str, List[str]]:
        """pay.js and the Google Pay sheet."""
        return {
            "script-src": ["https://pay.google.com"],
            "frame-src": ["https://pay.google.com"],
            "connect-src": ["https://pay.google.com"],
        }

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
        return [
            {
                "key": "google_pay_production", "label": N_("Production mode"), "type": "boolean", "default": False,
                "description": N_("Off: Google's TEST environment (dummy cards, no approval needed). On: real cards; needs the Google merchant ID and Google's approval of the integration."),
            },
            {
                "key": "google_pay_merchant_id", "label": N_("Google merchant ID"), "type": "text", "default": "",
                "description": N_("From the Google Pay & Wallet Console (12-18 characters). Required in production."),
            },
            {
                "key": "google_pay_merchant_name", "label": N_("Merchant name"), "type": "text", "default": "",
                "description": N_("Shown in the Google Pay sheet. Empty: the store name."),
            },
            {
                "key": "google_pay_processor", "label": N_("Payment processor"), "type": "select", "default": "",
                "options": [
                    {"value": "", "label": N_("Auto (first enabled)")},
                    {"value": "stripe", "label": "Stripe (stripe)"},
                ],
                "description": N_("Plugin id of the processor that charges Google Pay (e.g. stripe). Empty: the first enabled one."),
            },
            {
                "key": "google_pay_networks", "label": N_("Card networks"), "type": "select", "default": "MASTERCARD,VISA,AMEX",
                "options": [
                    "MASTERCARD,VISA,AMEX",
                    "MASTERCARD,VISA",
                    "MASTERCARD,VISA,AMEX,DISCOVER,JCB",
                    "MASTERCARD,VISA,AMEX,DISCOVER,INTERAC,JCB",
                ],
                "description": N_("Card networks accepted by Google Pay."),
            },
        ]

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
