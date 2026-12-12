import pkgutil
from collections import defaultdict
from typing import NamedTuple, Any

from orjson import orjson

from BaseClasses import ItemClassification


class HydroneerItemData(NamedTuple):
    name: str
    item_id: int
    classification: ItemClassification
    type: str

class HydroneerLocationData(NamedTuple):
    name: str
    region: str
    condition: dict[str, int]
    type: str
    multiple: bool
    id: int

#class HydroneerShopData(NamedTuple):
#    name: str
#    region: str
#    has_fight: bool
#    unlock_item: str | None
#    base_id: int


class HydroneerRegionData:
    name: str
    locations: list[str]

    def __init__(self, name: str):
        self.name = name
        self.locations = []

class HydroneerRegionConnection:
    origin_region: str
    destination_region: str
    condition: dict[str, int]

    def __init__(self, cond: dict[str, int] | None, origin: str, destination: str):
        self.origin_region = origin
        self.destination_region = destination
        self.condition = cond if cond is not None else {}

class HydroneerData:
    items: dict[int, HydroneerItemData]
    locations: dict[str, HydroneerLocationData]
    regions: dict[str, HydroneerRegionData]
    #shops: dict[str, HydroneerShopData]
    #shops_by_region: dict[str, list[HydroneerShopData]]
    connections: list[HydroneerRegionConnection]

    def __init__(self) -> None:
        self.items = {}
        self.locations = {}
        self.regions = {}
        #self.shops = {}
        #self.shops_by_region = {}
        self.connections = []


def load_json_data(data_name: str) -> list[dict[str, Any]]:
    return orjson.loads(pkgutil.get_data(__name__, "data/" + data_name))


#def populate_data_shops() -> dict[str, HydroneerShopData]:
    shops = {}
    shops_json = load_json_data("shops.json")
    for shop in shops_json:
        shop_name = shop.get("name")
        shop_region = shop.get("region")
        shop_has_fight = shop.get("has_fight", False)
        shop_unlock_item = shop.get("unlock_item")
        base_id = shop.get("base_id")

        new_shop = HydroneerShopData(
            shop_name,
            shop_region,
            shop_has_fight,
            shop_unlock_item,
            base_id,
        )

        shops[shop_name] = new_shop

    return shops

def _init() -> None:
    data.items = populate_data_items()
    data.locations = populate_data_locations()
    data.regions = populate_data_regions()
    data.connections = populate_data_connections()
    #data.shops = populate_data_shops()
    #data.shops_by_region = group_shops_by_region(data.shops)

def populate_data_locations() -> dict[str, HydroneerLocationData]:
    locations = {}
    locations_json = load_json_data("locations.json")
    print(len(locations_json))
    for location in locations_json:
        location_name: str = location["name"]
        location_condition = location["condition"]
        multiple = location["multiple"] if location.get("multiple") else False
        location_id = location["id"] if location.get("id") else None
        if location_id is None:
            raise RuntimeError("At least one location doesn't have id")

        new_location = HydroneerLocationData(
            location_name,
            location["location"],
            location_condition,
            location["type"],
            multiple,
            location_id
        )

        locations[location_name] = new_location

    return locations

def populate_data_items() -> dict[int, HydroneerItemData]:
    items = {}
    items_json = load_json_data("items.json")
    functionless_items_json = load_json_data("functionless_items.json")
    vehicle_store_items = load_json_data("vehicle_store.json")
    All_items_json = items_json + functionless_items_json + vehicle_store_items
    item_id = 0
    for item in All_items_json:
        item_name: str = item["name"]
        classification = None
        if item["progressive"] == 0:
            classification = ItemClassification.filler
        elif item["progressive"] == 1:
            classification = ItemClassification.progression
        elif item["progressive"] == 2:
            classification = ItemClassification.useful
        elif item["progressive"] == 3:
            classification = ItemClassification.progression | ItemClassification.skip_balancing
        elif item["progressive"] == 4:
            classification = (ItemClassification.progression | ItemClassification.skip_balancing |
                              ItemClassification.deprioritized)
        elif item["progressive"] == 5:
            classification = ItemClassification.trap
        else:
            raise ValueError(f"Unknown classification '{item['progressive']}' for {item_name}")

        items[item_id] = HydroneerItemData(
            item_name,
            item_id,
            classification,
            item["type"]
        )

        item_id += 1

    return items

def populate_data_regions() -> dict[str, HydroneerRegionData]:
    regions = {}
    claimed_locations = set()
    regions_json = load_json_data("regions.json")
    for region in regions_json:
        region_name = region["region_name"]
        current_region_data = HydroneerRegionData(
            region_name
        )

        for location_name in region["locations"]:
            if location_name in claimed_locations:
                raise AssertionError(f"Location {location_name} is claimed by two regions")

            current_region_data.locations.append(location_name)
            claimed_locations.add(location_name)

        current_region_data.locations.sort()

        regions[region_name] = current_region_data

    return regions

def populate_data_connections() -> list[HydroneerRegionConnection]:
    region_connections = []
    conns_json = load_json_data("connections.json")
    for conn in conns_json:
        conn_from = conn["from"]
        conn_to = conn["to"]
        conn_condition = conn["condition"]

        new_connection = HydroneerRegionConnection(
            conn_condition,
            conn_from,
            conn_to
        )

        region_connections.append(new_connection)

    return region_connections

#def group_shops_by_region(shops: dict[str, HydroneerShopData]) -> dict[str, list[HydroneerShopData]]:
    """
    Group the shops by the region where is the shop

    Args:
        shops: Every shop keyed by name

    Returns:
        Shop of each region
    """
    by_region = defaultdict(list)
    for shop in shops.values():
        by_region[shop.region].append(shop)

    return dict(by_region)

data = HydroneerData()
_init()