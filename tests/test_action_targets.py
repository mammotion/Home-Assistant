"""Which mower a mammotion.* action runs on."""

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import label_registry as lr

from .conftest import DOMAIN, MOWER, OTHER, FakeClient, entity_id


@pytest.fixture
def garden(hass: HomeAssistant, two_mowers: FakeClient) -> dict[str, str]:
    """The connected mower is in a labelled area on a floor, next to another integration's light."""
    floor = fr.async_get(hass).async_create("Ground").floor_id
    area = ar.async_get(hass).async_create("Garden", floor_id=floor).id
    label = lr.async_get(hass).async_create("Mowers").label_id
    registry = er.async_get(hass)
    device_id = registry.async_get(entity_id(hass, "lawn_mower", "lawn_mower")).device_id
    dr.async_get(hass).async_update_device(device_id, area_id=area, labels={label})
    light = registry.async_get_or_create("light", "demo", "1").entity_id
    registry.async_update_entity(light, area_id=area)
    return {"area_id": area, "floor_id": floor, "label_id": label}


@pytest.mark.parametrize("key", ["area_id", "floor_id", "label_id"])
async def test_target_expands_to_the_one_mower_in_it(
    hass: HomeAssistant, garden: dict[str, str], two_mowers: FakeClient, key: str
) -> None:
    await hass.services.async_call(DOMAIN, "end_current_job", {key: garden[key]}, blocking=True)

    assert len(two_mowers.sent) == 1


@pytest.mark.parametrize("target", [{"entity_id": "all"}, {"device_id": [MOWER, OTHER]}])
async def test_several_mowers_are_refused(
    hass: HomeAssistant, two_mowers: FakeClient, target: dict
) -> None:
    with pytest.raises(ServiceValidationError, match="exactly one"):
        await hass.services.async_call(DOMAIN, "end_current_job", target, blocking=True)

    assert not two_mowers.sent


@pytest.mark.parametrize("wrap", [str, lambda device_id: [device_id]])
async def test_device_id_and_entity_id_still_work(
    hass: HomeAssistant, two_mowers: FakeClient, wrap: type
) -> None:
    entity = entity_id(hass, "lawn_mower", "lawn_mower")
    for target in ({"device_id": wrap(MOWER)}, {"entity_id": wrap(entity)}):
        await hass.services.async_call(DOMAIN, "end_current_job", target, blocking=True)

    assert len(two_mowers.sent) == 2


@pytest.mark.parametrize("action", ["start_mowing", "start_planned_mowing"])
async def test_only_mower_entities_are_accepted(
    hass: HomeAssistant, two_mowers: FakeClient, action: str
) -> None:
    button = entity_id(hass, "button", "end_current_job")
    with pytest.raises(ServiceValidationError, match="not a Mammotion mower"):
        await hass.services.async_call(DOMAIN, action, {"entity_id": button}, blocking=True)
    assert not two_mowers.sent
