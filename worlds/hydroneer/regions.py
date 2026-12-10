from typing import TYPE_CHECKING

from BaseClasses import Region
from .game_data import data
from ..generic.Rules import add_rule

if TYPE_CHECKING:
    from . import HydroneerWorld


def create_regions(world: "HydroneerWorld") -> dict[str, Region]:
    regions: dict[str, Region] = {}

    #Create menu region
    menu = Region("Menu", world.player, world.multiworld)
    world.multiworld.regions.append(menu)

    #Create regions and add to multiworld
    for region_name, region_data in data.regions.items():
        new_region = Region(region_name, world.player, world.multiworld)
        regions[region_name] = new_region
        world.multiworld.regions.append(new_region)

    return regions

def connect_regions(world: "HydroneerWorld"):
    player = world.player

    for connection in data.connections:
        origin = world.multiworld.get_region(connection.origin_region, player)
        destination = world.multiworld.get_region(connection.destination_region, player)
        entrance = origin.connect(destination)

        #Connection condition
        if connection.condition:
            for cond in connection.condition.keys():
                amount = connection.condition[cond]
                add_rule(entrance, lambda state, con = cond, pl = player, am=amount: state.has(con, pl, am))
