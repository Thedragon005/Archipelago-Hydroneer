from worlds.generic.Rules import add_rule
from worlds.hydroneer import GOAL_REGIONS
from worlds.hydroneer.options import GoalRequirement

FARMING_KIT = [
    "Empty Soup Bowl",
    "Trowel",
    "Carrot Seed",
    "Tomato Seed",
    "Stove",
    "Cooking Pot",
    "Cooking Knife",
]

CORESTONE_BASIC_MINING = [
    "Drill T3",
    "Harvester T3",
]

T3_MINING_ITEMS = [
    "Drill T3",
    "Harvester T3",
    "Water Filter Hook",
    "Conveyor (Straight)",
    "Logic Spanner Hurler",
    "Logic Durability Reader",
    "Logic Flip Hook",
    "Logic Straight Cable",
    "Logic Elbow Cable",
    "Repair Tool Bag",
]

LOGIC_AUTOMATION_ITEMS = [
    "Logic Counter",
    "Logic Dual Equals",
    "Logic Repeater",
]


# --- Item / Tier Helper Predicates ---

def has_farming_kit(state, player: int) -> bool:
    return state.has_all(FARMING_KIT, player)

def has_fishing_rod(state, player: int) -> bool:
    return state.has("Fishing Rod", player)

def has_t1_pipes(state, player: int) -> bool:
    return (
        state.has_any(["Elbow Pipe T1", "Straight Pipe T1", "T Pipe T1"], player)
    )

def has_t2_pipes(state, player: int) -> bool:
    return (
        state.has_any(["Elbow Pipe T2", "Straight Pipe T2", "T Pipe T2"], player)
    )

def has_t3_pipes(state, player: int) -> bool:
    return (
        state.has_any(["Elbow Pipe T3", "Straight Pipe T3", "T Pipe T3"], player)
    )

def has_t1_water(state, player: int) -> bool:
    return (
        state.has_any(["Pipe Intake T1", "Pipe Intake T2", "Pipe Intake T3"], player)
        and (has_t1_pipes(state, player) or has_t2_pipes(state, player) or has_t3_pipes(state, player))
    )

def has_conveyor_straight(state, player: int) -> bool:
    return (
        state.has("Conveyor (Straight)",player)
    )

def has_automated_farming(state, player: int) -> bool:
    return (
        has_farming_kit(state, player)
        and has_t1_water(state, player)
        and has_conveyor_straight(state, player)
        and has_conveyor_turn(state, player)
        and state.has_any(LOGIC_AUTOMATION_ITEMS, player)
    )

def has_t2_water(state, player: int) -> bool:
    return (
        state.has_any(["Pipe Intake T2", "Pipe Intake T3"], player)
        and (has_t2_pipes(state, player) or has_t3_pipes(state, player))
    )


def has_t3_water(state, player: int) -> bool:
    return (
        state.has("Pipe Intake T3", player)
        and (has_t3_pipes(state, player))
    )


def has_repair(state, player: int) -> bool:
    return state.has_any(["Repair Tool Bag", "Spanner"], player)


def has_conveyor_turn(state, player: int) -> bool:
    return state.has_any(["Conveyor (Left)", "Conveyor (Right)"], player)


def has_t1_mining(state, player: int) -> bool:
    return (
        state.has_all(["Drill T1", "Harvester T1"], player)
        and has_t1_water(state, player)
        and has_repair(state, player)
    )


def has_t2_mining(state, player: int) -> bool:
    return (
        state.has_all(["Drill T2", "Harvester T2"], player)
        and has_t2_water(state, player)
        and has_repair(state, player)
    )


def has_t3_mining(state, player: int) -> bool:
    return (
        state.has_all(T3_MINING_ITEMS, player)
        and has_t3_water(state, player)
        and has_conveyor_turn(state, player)
    )


def has_corestone_drill_and_t3_water(state, player: int) -> bool:
    return (
        state.has_all(CORESTONE_BASIC_MINING, player)
        and has_t3_water(state, player)
        and has_repair(state, player)
    )




def has_smelting_or_t1(state, player: int) -> bool:
    return state.has_any(["Smelter", "Furnace"], player) or has_t1_mining(state, player)


# --- Rule Group Application ---

def apply_rule_group(world, player: int, location_names: list[str], predicate) -> None:
    """Attach the same requirement predicate to a group of location names."""
    for loc_name in location_names:
        add_rule(world.get_location(loc_name), lambda state, pred=predicate: pred(state, player))

def append_connection_rule(world, player: int, from_name: str, to_name: str, rule) -> None:
    """AND a new rule onto an existing entrance's access_rule."""
    region = world.get_region(from_name)
    for entrance in region.exits:
        if entrance.connected_region and entrance.connected_region.name == to_name:
            old_rule = entrance.access_rule
            entrance.access_rule = lambda state, old=old_rule, new=rule: old(state) and new(state)
            return
    # Fallback if the entrance somehow doesn't exist yet
    region.connect(world.get_region(to_name), rule=rule)

def build_resource_groups() -> dict[str, list[str]]:
    # All resources share the same achievement steps: 1-30 inclusive, then every 10 from 40 to 1000.
    steps = list(range(1, 31)) + list(range(40, 1001, 10))

    resources = [
        ("Iron", "Harvest", [(1, 100, "manual"), (101, 450, "t1"), (451, 750, "t2"), (751, 1000, "t3")]),
        ("Gold", "Harvest", [(1, 80, "manual"), (81, 400, "t1"), (401, 700, "t2"), (701, 1000, "t3")]),
        ("Shard", "Harvest", [(1, 25, "manual"), (26, 200, "t1"), (201, 600, "t2"), (601, 1000, "t3")]),
        ("Corestone", "Harvest", [(1, 400, "t2"), (401, 1000, "t3")]),
        ("Cloutium", "Harvest", [(1, 100, "t1"), (101, 500, "t2"), (501, 1000, "t3")]),
        ("Emerald", "Cut", [(1, 15, "manual"), (16, 150, "t1"), (151, 550, "t2"), (551, 1000, "t3")]),
        ("Sapphire", "Cut", [(1, 10, "manual"), (11, 100, "t1"), (101, 500, "t2"), (501, 1000, "t3")]),
        ("Ruby", "Cut", [(1, 40, "t1"), (41, 350, "t2"), (351, 1000, "t3")]),
        ("Onyx", "Cut", [(1, 200, "t2"), (201, 1000, "t3")]),
    ]

    groups: dict[str, list[str]] = {"t1": [], "t2": [], "t3": []}
    for res_name, action, ranges in resources:
        for step in steps:
            tier = "manual"
            for start, end, t in ranges:
                if start <= step <= end:
                    tier = t
                    break
            if tier in groups:
                groups[tier].append(f"{action} {step} {res_name}")
    return groups


def build_crafting_groups() -> dict[str, list[str]]:
    craft_items = ["Axe", "Dagger", "Necklace", "Ring", "Sword"]
    groups: dict[str, list[str]] = {
        "t1_mining": [],
        "t2_mining": [],
        "corestone_t3_water": [],
        "t3_mining": [],
        "scrap": [],
    }

    for metal in ["Iron", "Gold"]:
        for c_item in craft_items:
            for qty in [25, 50]:
                groups["t1_mining"].append(f"Sell {qty} {metal} {c_item}")

    for c_item in craft_items:
        for qty in [1, 5]:
            groups["t1_mining"].append(f"Sell {qty} Cloutium {c_item}")
        for qty in [10, 25, 50]:
            groups["t2_mining"].append(f"Sell {qty} Cloutium {c_item}")

        for qty in [1, 5]:
            groups["t2_mining"].append(f"Sell {qty} Corestone {c_item}")
        for qty in [10, 25]:
            groups["corestone_t3_water"].append(f"Sell {qty} Corestone {c_item}")
        groups["t3_mining"].append(f"Sell 50 Corestone {c_item}")

        for qty in [1, 5, 10, 25, 50]:
            groups["scrap"].append(f"Sell {qty} Scrap {c_item}")

    return groups


def build_guild_quest_groups() -> dict[str, list[str]]:
    all_farming_qtys = [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]
    mid_qtys = range(15, 31, 5)
    high_qtys = range(35, 51, 5)

    return {
        "farming_kit": [f"Complete {qty} Farming Quest(s)" for qty in all_farming_qtys],
        "t1_mining": [
            *(f"Complete {qty} Prospecting Quest(s)" for qty in mid_qtys),
            *(f"Complete {qty} Crafting Quest(s)" for qty in mid_qtys),
        ],
        "t1_water": [f"Complete {qty} Farming Quest(s)" for qty in mid_qtys],
        "t2_mining": [
            *(f"Complete {qty} Prospecting Quest(s)" for qty in high_qtys),
            *(f"Complete {qty} Crafting Quest(s)" for qty in high_qtys),
        ],
        "automated_farming": [f"Complete {qty} Farming Quest(s)" for qty in high_qtys],
    }


def set_rules(world, player: int) -> None:
    player = world.player
    mw = world.multiworld

    goal_regions = [GOAL_REGIONS[name] for name in sorted(world.options.goal.value)]

    if world.options.goal_requirement == GoalRequirement.option_all:
        mw.completion_condition[player] = (
            lambda state: all(state.can_reach_region(region, player) for region in goal_regions)
        )
    else:
        mw.completion_condition[player] = (
            lambda state: any(state.can_reach_region(region, player) for region in goal_regions)
        )

    res_groups = build_resource_groups()
    craft_groups = build_crafting_groups()
    guild_groups = build_guild_quest_groups()

    # Map each logical rule group to its requirement predicate.
    # Edit a group's predicate here to change requirements across all matching locations.
    rule_groups = [
        # 1. Ores & Gems
        (res_groups["t1"], has_t1_mining),
        (res_groups["t2"], has_t2_mining),
        (res_groups["t3"], has_t3_mining),

        # 2. Crafting (Sell)
        (craft_groups["t1_mining"], has_t1_mining),
        (craft_groups["t2_mining"], has_t2_mining),
        (craft_groups["corestone_t3_water"], has_corestone_drill_and_t3_water),
        (craft_groups["t3_mining"], has_t3_mining),
        (craft_groups["scrap"], has_smelting_or_t1),

        # 3. Guild Quests
        (guild_groups["farming_kit"], has_farming_kit),
        (guild_groups["t1_mining"], has_t1_mining),
        (guild_groups["t1_water"], has_t1_water),
        (guild_groups["t2_mining"], has_t2_mining),
        (guild_groups["automated_farming"], has_automated_farming),

        # 4. King's Quests
        (["Stage 2: The Royal Stew"], has_automated_farming),
        (["Stage 3: The Ceremonial Sword"], has_t2_mining),
        (["Stage 4: The Royal Catch"], has_fishing_rod),
        (["Stage 5: The Cloutium Ring"], has_corestone_drill_and_t3_water),
    ]

    # Region rules
    append_connection_rule(world, player,
                           "Menu", "King's Quest - Entrance",
                           lambda state: has_t1_mining(state, player))

    append_connection_rule(world, player,
                           "King's Quest - Entrance", "King's Quest - First Floor",
                           lambda state: has_automated_farming(state, player) and has_t2_mining(state, player))

    append_connection_rule(world, player,
                           "King's Quest - First Floor", "King's Quest - Stairs",
                           lambda state: has_fishing_rod(state, player))

    append_connection_rule(world, player,
                           "King's Quest - Stairs", "King's Quest - Top Floor",
                           lambda state: has_corestone_drill_and_t3_water(state, player))

    for locations, predicate in rule_groups:
        print(f"Location: {locations}")
        print(f"Rules: {predicate}")
        apply_rule_group(world, player, locations, predicate)
