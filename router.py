"""Public Google Pay configuration for the storefront script (no secrets: the merchant ID is public)."""

from fastapi import APIRouter, Depends

from app.plugins.google_pay.config import google_pay_config
from app.services.store_settings import IStoreSettingsProvider, get_store_settings_provider

router = APIRouter(prefix="/google-pay", tags=["Plugin: Google Pay"])


@router.get("/config", summary="Google Pay settings the payment sheet needs")
def get_google_pay_config(store: IStoreSettingsProvider = Depends(get_store_settings_provider)) -> dict:
    extra = getattr(store.get_or_create_settings(), "extra_settings", None) or {}
    return google_pay_config(extra).public()
