# ZenShop Google Pay plugin

Google Pay button for the checkout of [ZenShop](https://github.com/DigitalMori/ZenShop), built on the Google Pay API. The wallet runs in the browser; its encrypted token is charged by an enabled payment plugin that processes Google Pay, such as the [Stripe plugin](https://github.com/DigitalMori/stripe-plugin) 2.3 or later. Without such a processor the button is hidden.

## Settings

| Setting | Default | Meaning |
|---|---|---|
| Production mode | off | Off: Google's TEST environment. On: real cards; needs the merchant ID and Google's approval of the integration. |
| Google merchant ID | empty | From the Google Pay & Wallet Console, 12 to 18 characters. Required in production. |
| Merchant name | empty | Shown in the Google Pay sheet. Empty: the page title. |
| Payment processor | empty | Plugin id of the processor, e.g. `stripe`. Empty: the first enabled one. |
| Card networks | `MASTERCARD,VISA,AMEX` | Any of AMEX, DISCOVER, INTERAC, JCB, MASTERCARD, VISA. |

## How it works

1. The amount comes from the server-side quote, VAT included.
2. The processor either receives the Google token or builds the request with its own SDK (core contract `app.core.wallets`).
3. Extra browser steps, such as 3-D Secure, are handled by the processor. The order is placed only after a verified server-side payment.

`GET /api/v1/plugins/google-pay/config` returns the public configuration. The plugin adds `https://pay.google.com` to the Content Security Policy.

## Install

Install it from the ZenShop Workshop, or copy this repository to `app/plugins/google_pay` of a ZenShop checkout. Enable it together with a payment processor plugin.

## Release

`.github/workflows/release.yml` publishes a release when `version` in `plugin.py` has no `vX.Y.Z` tag yet: it runs the tests against the ZenShop core (the `ZENSHOP_CORE_TOKEN` secret, read-only access to the private core repository, is required), then creates the tag and the GitHub release. Bump `version` and push to `main` to release; then import the tag from the ZenShop Workshop dashboard.

## Tests

The tests in `tests/` use ZenShop's fixtures: copy this repository to `app/plugins/google_pay` of a ZenShop checkout (a copy, not a symlink: the core refuses plugin folders outside `app/plugins`), then run from the ZenShop folder:

```bash
ENVIRONMENT=development python -m pytest -p tests.conftest <path to this repository>/tests
```

## License

GNU Affero General Public License v3.0 (see [LICENSE](LICENSE)), the same as ZenShop.
