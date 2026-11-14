from app.core.i18n import N_
from typing import List, Dict, Any, Optional
from fastapi import APIRouter
from sqlalchemy.orm import Session
from app.core.payment_methods import PaymentMethodRule
from app.core.plugins import BasePlugin


class GooglePayPlugin(BasePlugin):
    """Google Pay integration plugin providing a Google Pay checkout widget."""

    id = "google_pay"
    name = "Google Pay"
    version = "1.0.0"
    description = "Integrates Google Pay payment widget for the storefront."
    author = "ZenShop Team"
    provides_payment_method = True

    def get_extra_settings_schema(self) -> List[Dict[str, Any]]:
        return [
            {
                "key": "google_pay_merchant_id",
                "label": N_("Google Pay Merchant ID"),
                "type": "text",
                "default": "",
                "description": N_("Enter your Google Pay Merchant ID."),
            },
            {
                "key": "google_pay_merchant_name",
                "label": N_("Google Pay Merchant Name"),
                "type": "text",
                "default": "ZenShop Store",
                "description": N_("Enter the business name displayed to customers."),
            },
            {
                "key": "google_pay_environment",
                "label": N_("Google Pay Environment (TEST/PRODUCTION)"),
                "type": "text",
                "default": "TEST",
                "description": N_("Set to 'TEST' for testing or 'PRODUCTION' for live payments."),
            }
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
