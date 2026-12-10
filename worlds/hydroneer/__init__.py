from math import ceil
from typing import Any, ClassVar

import settings
from BaseClasses import Tutorial, Location
from Options import OptionError
from worlds.AutoWorld import WebWorld, World
from .const import BASE_OFFSET,GOAL_REGIONS
from .game_data import data
from .items import create_item_name_to_ap_id, HydroneerItem, offset_item_value, \
    create_item_groups, reverse_offset_item_value
from .locations import create_location_name_to_ap_id, create_location_groups, create_locations
from .options import OPTIONS_GROUP, HydroneerOptions,Goal, \
 CONSUMABLE_ITEMS, DEFAULT_CONSUMABLE_AMOUNT, DEFAULT_FILLER_WEIGHTS, \
 FILLER_ITEMS, DEFAULT_FILLER_SEQUENCE
from .regions import create_regions, connect_regions
from .rules import set_rules

# How many of each item to generate. Anything not here is added only once
ITEM_AMOUNTS = {

}

class WebHydroneer(WebWorld):
    """
    Webhost for Hydroneer.
    """

    theme = "stone"

    setup = Tutorial(
        "Multiworld Setup Guide",
        "Setup guide for Hydroneer.",
        "English",
        "setup_en.md",
        "setup/en",
        ["Thedragon005","BellaKairi"]
    )

    tutorials = [setup]
    option_groups = OPTIONS_GROUP

class HydroneerSettings(settings.Group):
    """
    Host side settings for Hydroneer, nothing is needed here
    """

class HydroneerWorld(World):
    game = "Hydroneer"
    web = WebHydroneer()
    topology_present = True

    item_pool: list[HydroneerItem]
    filler_sequence: list[str] = DEFAULT_FILLER_SEQUENCE
    consumables_amounts: dict[str, tuple[int, int]]

    options_dataclass = HydroneerOptions
    options: HydroneerOptions

    allow_surplus_items = True

    item_name_to_id = create_item_name_to_ap_id()
    location_name_to_id = create_location_name_to_ap_id()

    item_name_groups = create_item_groups(data.items)
    location_name_groups = create_location_groups(data.locations)

    required_client_version = (0, 6, 3)

    settings: ClassVar[HydroneerSettings]

    @staticmethod

    def sphere_ordered_locations(self) -> list[Location]:
        """
        Every filled location of the multiworld in sphere order
        """
        order = getattr(self.multiworld, "hydroneer_sphere_order", None)
        if order is None:
            order = [location for sphere in self.multiworld.get_spheres() for location in sphere]
            self.multiworld.sphere_ordered_locations = order

        return order

    def generate_early(self) -> None:
        self.consumables_amounts: dict[str, tuple[int, int]] = {}

        weights = { name: DEFAULT_FILLER_WEIGHTS[name] for name in FILLER_ITEMS }
        weights.update(self.options.filler_weights.value)

        self.filler_sequence = [name for name in sorted(weights) for _ in range(weights[name])]
        if not self.filler_sequence:
            raise OptionError("Hydroneer: every filler weight is 0, at least one has to "
                              "be above it to fill the item pool")

        # Guard is goal.value is empty (one at random)
        if not self.options.goal.value:
            self.options.goal.value = {self.random.choice(sorted(GOAL_REGIONS))}

        #self.highest_location_level = MAX_GEAR_LEVEL
        #if self.options.exclude_endgame_locations != ExcludeEndgameLocations.option_included:
        #    self.highest_location_level = max(GOAL_LEVEL_CAPS.get(name, MAX_GEAR_LEVEL)
        #                                      for name in self.options.goal.value)

    def create_items(self) -> None:
        self.item_pool = []

        excluded_types = ["Journal", "Character", "Trap"]
        #if not (self.options.shopsanity and self.options.fighting_merchant): excluded_types.append("Merchant Unlock")
        excluded_names = []
        #if not self.options.gestral_shuffle: excluded_names.append("Lost Gestral")
        #if not self.options.shuffle_free_aim: excluded_names.append("Free Aim")
        print(len(data.items.items()))
        for item_id, item_data in data.items.items():
            if item_data.type in excluded_types or item_data.name in excluded_names:
                continue

            for _ in range(ITEM_AMOUNTS.get(item_data.name, 1)):
                self.item_pool.append(self.create_item_by_id(item_id))

        #Add filler to match the amount of locations
        free_locations = len(self.multiworld.get_unfilled_locations(self.player))
        remaining_items_to_generate = free_locations - len(self.item_pool)
        print("REMAIN" + str(remaining_items_to_generate))

        if remaining_items_to_generate < 0:
            raise OptionError(f"Hydroneer: the item pool holds {len(self.item_pool)} items but only "
                            f"{free_locations} locations are open. Include more locations or pick a further goal"
            )

        #trap_chance = self.options.trap_chance
        #for i in range(0, remaining_items_to_generate):
        #    if self.random.randint(1, 100) <= trap_chance:
        #        #Reference trap weights when more trap types are implemented
        #        item_name = "Feet Trap"
        #    else:
        #        item_name = self.filler_sequence[i % len(self.filler_sequence)]
        #    self.item_pool.append(self.create_item(item_name))

        #Fill the pool with "Nothings" if needed
        if remaining_items_to_generate > 0:
            for _ in range(remaining_items_to_generate):
                self.item_pool.append(self.create_item("Nothing"))
        self.multiworld.itempool += self.item_pool

    def fill_slot_data(self) -> dict[str, Any]:
        slot_data: dict[str, Any] = {
            "options": self.options.as_dict(
                "goal", "goal_requirement",
                #"char_shuffle", "starting_char", "gestral_shuffle", "gear_scaling", "shuffle_free_aim",
                #"exclude_endgame_locations", "exclude_endless_tower", "exclude_superbosses",

                # Chroma
                #"chroma_pack_type", "min_chroma_pack", "max_chroma_pack",

                # SHOP
                #"shopsanity", "location_per_shop", "extra_location_per_shop", "show_shop_items", "create_hint",
                #"create_hint_extra"
            ),

            #"totals": {
            #    "pictos": len(self.item_name_groups["Picto"]),
            #    "weapons": len(self.item_name_groups["Weapon"]),
            #},
        }

        #if self.options.chroma_pack_type == ChromaPackType.option_random_fixed_range:
        #    slot_data["chroma"] = self.random.randint(self.options.min_chroma_pack.value,
        #                                              self.options.max_chroma_pack.value)

        #slot_data["consumables"] = self.consumable_slot_data()
        #slot_data["max_gear_level"] = self.max_gear_level()
        #slot_data["exclusion_level"] = self.highest_location_level
        #slot_data.update(self.gear_scaling_slot_data())

        #if self.options.shopsanity:
        #    slot_data["shops"] = self.shop_slot_data()

        return slot_data

    def create_item(self, name: str) -> HydroneerItem:
        return self.create_item_by_id(reverse_offset_item_value(self.item_name_to_id[name]))

    def create_item_by_id(self, item_id: int) -> HydroneerItem:
        item_data = data.items[item_id]

        return HydroneerItem(item_data.name, item_data.classification, offset_item_value(item_id), self.player)

    def get_pre_fill_items(self) -> list[HydroneerItem]:
        return [self.create_item(self.get_filler_item_name())]

    def get_filler_item_name(self) -> str:
        return self.random.choice(self.filler_sequence)

    def create_regions(self) -> None:
        regions = create_regions(self)
        connect_regions(self)
        create_locations(self, regions)

    def set_rules(self):
        set_rules(self,self.player)
