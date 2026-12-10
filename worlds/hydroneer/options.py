from dataclasses import dataclass
from Options import Choice, PerGameCommonOptions, StartInventory, OptionGroup, Toggle, Range, OptionCounter, OptionSet
from worlds.hydroneer.const import GOAL_REGIONS

CONSUMABLE_ITEMS = frozenset({
    "Nothing",
})

DEFAULT_CONSUMABLE_AMOUNT = 5

# How ofter each filer shows up in the rotation that fill the pool
# Could add an option to modify this
#FILLER_ITEMS = CONSUMABLE_ITEMS | { "Chroma Pack" }
FILLER_ITEMS = CONSUMABLE_ITEMS

DEFAULT_FILLER_WEIGHTS = {
    "Nothing": 2,
}

DEFAULT_FILLER_SEQUENCE = [name for name in sorted(DEFAULT_FILLER_WEIGHTS)
                           for _ in range(DEFAULT_FILLER_WEIGHTS[name])]

class Goal(OptionSet):
    """
    The victory condition for your run. Pick one or several.
    Allowed values: paintress, curator, clea, painted_love, simon, osquio
    Leaving it empty rolls one for you.
    """
    display_name = "Goal"
    valid_keys = frozenset(GOAL_REGIONS)
    default = frozenset({"kings_quest"})

class GoalRequirement(Choice):
    """
    Only matters when you picked several goals.
    All: every goal has to be done to win.
    Any: the first one you reach wins, you choose your route in game.
    """
    display_name = "Goal Requirement"
    option_all = 0
    option_any = 1
    default = 0

class FillerWeights(OptionCounter):
    """
    How often each filler shows up when the pool needs to be filled
    A key you remove keeps its default and a key set to 0 never shows up at all (if you don't want Colour of lumina...)
    Allowed keys: Chroma Catalyst, Polished Chroma Catalyst, Resplendent Chroma Catalyst,
    Grandiose Chroma Catalyst, Colour of Lumina, Chroma Pack
    """
    display_name = "Filler Weights"
    valid_keys = FILLER_ITEMS
    min = 0
    max = 100
    default = dict(DEFAULT_FILLER_WEIGHTS)

class HydroneerStartInventory(StartInventory):
    """
    Start with these items
    """

@dataclass
class HydroneerOptions(PerGameCommonOptions):
    goal: Goal
    goal_requirement: GoalRequirement
    filler_weights: FillerWeights
    # AP base
    start_inventory: HydroneerStartInventory

OPTIONS_GROUP = [
    #OptionGroup(
    #    "Shop", [
    #        Shopsanity,
    #        LocationPerShop,
    #        FightingMerchant,
    #        ExtraLocationPerShop,
    #        MinPriceShop,
    #        MaxPriceShop,
    #        ShowShopItems,
    #        CreateHintAutomaticallyShop,
    #        CreateHintAutomaticallyExtraShop,
    #   ]),
    #OptionGroup(
    #    "Fillers & Consumables", [
    #        FillerWeights,
    #        ConsumableRollType,
    #        ConsumableMin,
    #        ConsumableMax
    #    ]),
    OptionGroup(
        "Item & Location Options", [
            HydroneerStartInventory,
        ]),
]