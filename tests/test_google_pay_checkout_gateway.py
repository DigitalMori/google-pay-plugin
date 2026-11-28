"""Google Pay plugin checkout gateway: its button (dark in both themes) and the flow charged through Stripe Checkout.

Run from a ZenShop checkout (it needs ZenShop's conftest and database fixtures):
install the plugin as app/plugins/google_pay (and the Stripe plugin as app/plugins/stripe), copy this file into
ZenShop/tests/ and run pytest.
"""

from app.core.plugin_contracts import CheckoutGatewayProvider
from app.core.plugin_registry import PluginRegistry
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


def test_flow_is_charged_through_stripe_checkout(client):
    from app.core.plugins import plugin_manager
    from tests.conftest import CUSTOMER_HEADERS, TestingSessionLocal

    with TestingSessionLocal() as session:
        plugin_manager.toggle_plugin("google_pay", True, session)
    page = client.get("/checkout", headers=CUSTOMER_HEADERS).text
    assert "id: 'google_pay'" in page
    assert "window.ZenShopStripeCheckout.start(ctx, { wallet: 'google_pay', label: 'Google Pay' })" in page
