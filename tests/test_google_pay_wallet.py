"""Google Pay 2.0: settings, public configuration, CSP and the storefront flow on the core wallet endpoints.

Run inside a ZenShop checkout with the plugin installed as app/plugins/google_pay.
"""

from app.core.plugin_contracts import CheckoutGatewayProvider, StorefrontCspProvider
from app.core.plugin_registry import PluginRegistry
from app.plugins.google_pay.config import google_pay_config
from app.plugins.google_pay.plugin import GooglePayPlugin


def test_declares_a_valid_secondary_checkout_button():
    plugin = GooglePayPlugin()
    assert isinstance(plugin, CheckoutGatewayProvider)
    registry = PluginRegistry()
    registry.register(plugin)
    [gateway] = registry.get_active_checkout_gateways()
    assert (gateway["id"], gateway["name"], gateway["slot"]) == ("google_pay", "Google Pay", "secondary")
    assert 'data-gateway="google_pay"' in gateway["button_html"]


def test_button_stays_black_with_white_text_in_the_light_theme():
    html = GooglePayPlugin().get_checkout_gateway()["button_html"]
    assert "background-color: #000000 !important; color: #ffffff !important;" in html
    assert "force-white-text" in html


def test_settings_and_public_config():
    test = google_pay_config({})
    assert test.public() == {
        "environment": "TEST", "merchant_id": "", "merchant_name": "", "processor": "",
        "networks": ["MASTERCARD", "VISA", "AMEX"], "auth_methods": ["PAN_ONLY", "CRYPTOGRAM_3DS"], "ready": True,
    }
    prod = google_pay_config({"google_pay_production": "true", "google_pay_merchant_id": "BCR2DN4T7ABC1234",
                              "google_pay_networks": "visa, jcb, nope", "google_pay_processor": "Stripe"})
    assert (prod.environment, prod.ready, prod.networks, prod.processor) == ("PRODUCTION", True, ("VISA", "JCB"), "stripe")
    assert google_pay_config({"google_pay_production": True, "google_pay_merchant_id": "short"}).ready is False


def test_csp_allows_only_google_pay():
    plugin = GooglePayPlugin()
    assert isinstance(plugin, StorefrontCspProvider)
    assert plugin.get_storefront_csp_sources() == {
        "script-src": ["https://pay.google.com"], "frame-src": ["https://pay.google.com"], "connect-src": ["https://pay.google.com"],
    }


def test_flow_uses_the_core_wallet_endpoints():
    from pathlib import Path
    script = (Path(__file__).resolve().parents[1] / "templates" / "checkout_gateway.jinja2").read_text(encoding="utf-8")
    assert "/api/v1/wallets/google_pay" in script and "loadPaymentData" in script
    assert "ZenShopStripeCheckout" not in script and "stripe" not in script.lower().replace("e.g. stripe", "")
    assert "ZenShopWalletProcessors" in script and "walletMethods" in script and "handleAction" in script
