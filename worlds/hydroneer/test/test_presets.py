"""
Basically just test some presets if every item is accessible and goal reachable
"""
from . import HydroneerTestBase


class TestGoalPaintress(HydroneerTestBase):
    options = {"goal": "paintress"}


class TestGoalClea(HydroneerTestBase):
    options = {"goal": "clea"}


class TestGoalSimonEverythingIncluded(HydroneerTestBase):
    options = {
        "goal": "simon",
        "exclude_endgame_locations": "included",
        "exclude_endless_tower": "included",
        "exclude_superbosses": "included",
    }


class TestFillerExclusionMode(HydroneerTestBase):
    options = {
        "exclude_endgame_locations": "filler",
        "exclude_endless_tower": "filler",
        "exclude_superbosses": "filler",
    }


class TestFullShuffle(HydroneerTestBase):
    options = {
        "char_shuffle": True,
        "starting_char": "maelle",
        "gestral_shuffle": True,
        "shuffle_free_aim": True,
    }


class TestNoShopsanity(HydroneerTestBase):
    options = {"shopsanity": False}


class TestShopsWithoutFightingMerchant(HydroneerTestBase):
    options = {"shopsanity": True, "fighting_merchant": False}


class TestShopsMinimalSlots(HydroneerTestBase):
    options = {
        "goal": "paintress",
        "shopsanity": True,
        "location_per_shop": 0,
        "extra_location_per_shop": 0,
    }


class TestSpherePlacementScaling(HydroneerTestBase):
    options = {"gear_scaling": "sphere_placement"}


class TestBalancedRandomScaling(HydroneerTestBase):
    options = {"gear_scaling": "balanced_random"}


class TestAreaLogicHard(HydroneerTestBase):
    options = {"area_logic": "hard"}


class TestAreaLogicNone(HydroneerTestBase):
    options = {"area_logic": "no_logic"}


class TestTrapsEverywhere(HydroneerTestBase):
    options = {"trap_chance": 100}


class TestCustomMaxEquipLevel(HydroneerTestBase):
    options = {"max_equip_level": "custom", "custom_max_equip_level": 12}