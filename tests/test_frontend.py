"""Bundled card registration, upgrades and YAML resource handling."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from homeassistant.components.lovelace import LOVELACE_DATA
from homeassistant.components.lovelace.resources import (
    ResourceStorageCollection,
    ResourceYAMLCollection,
)

from custom_components.masterbuilt_gravity.frontend import (
    CARD_PATH,
    LEGACY_PATH,
    async_setup_frontend,
)


async def test_resource_upgrade_and_repeat(hass):
    """Migrate old HACS resources, deduplicate, preserve unrelated cards."""
    resources = ResourceStorageCollection(hass, AsyncMock())
    resources.loaded = True
    old = await resources.async_create_item({"url": LEGACY_PATH, "res_type": "module"})
    await resources.async_create_item({"url": CARD_PATH + "?v=old", "res_type": "module"})
    other = await resources.async_create_item({"url": "/other.js", "res_type": "module"})
    hass.data[LOVELACE_DATA] = SimpleNamespace(resources=resources)
    hass.http = SimpleNamespace(async_register_static_paths=AsyncMock())
    with patch(
        "custom_components.masterbuilt_gravity.frontend.async_get_integration",
        return_value=SimpleNamespace(version="0.9.0"),
    ):
        await async_setup_frontend(hass)
        await async_setup_frontend(hass)
    assert resources.async_items() == [
        {"id": old["id"], "url": CARD_PATH + "?v=0.9.0", "type": "module"}, other,
    ]
    path = hass.http.async_register_static_paths.call_args.args[0][0]
    assert path.url_path == CARD_PATH
    assert path.cache_headers is False


@pytest.mark.parametrize("legacy_data", [False, True])
async def test_new_install(hass, legacy_data):
    resources = ResourceStorageCollection(hass, AsyncMock())
    resources.loaded = True
    hass.data[LOVELACE_DATA] = (
        {"resources": resources} if legacy_data else SimpleNamespace(resources=resources)
    )
    hass.http = SimpleNamespace(async_register_static_paths=AsyncMock())
    with patch(
        "custom_components.masterbuilt_gravity.frontend.async_get_integration",
        return_value=SimpleNamespace(version="0.9.0"),
    ):
        await async_setup_frontend(hass)
    assert len(resources.async_items()) == 1
    assert resources.async_items()[0]["url"] == CARD_PATH + "?v=0.9.0"


async def test_yaml_resources_untouched(hass, caplog):
    items = [{"url": "/custom.js", "type": "module"}]
    hass.data[LOVELACE_DATA] = SimpleNamespace(resources=ResourceYAMLCollection(items))
    hass.http = SimpleNamespace(async_register_static_paths=AsyncMock())
    with patch(
        "custom_components.masterbuilt_gravity.frontend.async_get_integration",
        return_value=SimpleNamespace(version="0.9.0"),
    ):
        await async_setup_frontend(hass)
    assert items == [{"url": "/custom.js", "type": "module"}]
    assert CARD_PATH in caplog.text
