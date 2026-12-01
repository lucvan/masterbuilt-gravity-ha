"""Serve and register the bundled cook card."""
from __future__ import annotations

import logging
from pathlib import Path
from urllib.parse import urlsplit

from homeassistant.components.http import StaticPathConfig
from homeassistant.components.lovelace.resources import ResourceStorageCollection
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

_LOGGER = logging.getLogger(__name__)
CARD_PATH = "/masterbuilt_gravity/masterbuilt-cook-card.js"
LEGACY_PATH = "/hacsfiles/masterbuilt-cook-card/masterbuilt-cook-card.js"


async def async_setup_frontend(hass: HomeAssistant) -> None:
    """Register once at integration setup, independent of grill count or reloads."""
    integration = await async_get_integration(hass, "masterbuilt_gravity")
    url = f"{CARD_PATH}?v={integration.version}"
    await hass.http.async_register_static_paths([
        StaticPathConfig(
            CARD_PATH, str(Path(__file__).parent / "www" / "masterbuilt-cook-card.js"),
            False,
        )
    ])
    lovelace = hass.data["lovelace"]
    # HA 2024.11 stores a dict; newer versions use LovelaceData.
    resources = lovelace["resources"] if isinstance(lovelace, dict) else lovelace.resources
    if not isinstance(resources, ResourceStorageCollection):
        _LOGGER.warning(
            "Dashboard resources use YAML: add %s as a module resource and remove "
            "the old masterbuilt-cook-card HACS resource if present", url,
        )
        return

    # Loading via this public method also sets the collection's loaded flag.
    await resources.async_get_info()
    matches = [
        item for item in resources.async_items()
        if urlsplit(item["url"]).path in (CARD_PATH, LEGACY_PATH)
        and not urlsplit(item["url"]).netloc
    ]
    if matches:
        first, *duplicates = matches
        if first["url"] != url or first["type"] != "module":
            await resources.async_update_item(
                first["id"], {"url": url, "res_type": "module"}
            )
        for item in duplicates:
            await resources.async_delete_item(item["id"])
    else:
        await resources.async_create_item({"url": url, "res_type": "module"})
