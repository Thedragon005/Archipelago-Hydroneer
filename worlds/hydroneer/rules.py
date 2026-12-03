from worlds.generic.Rules import add_rule, set_rule

FARMING_KIT = [
    "Empty Soup Bowl",
    "Trowel",
    "Carrot Seeds",
    "Tomato Seeds",
    "Stove",
    "Cooking Pot",
]


def has_farming_kit(state, player: int) -> bool:
    return state.has_all(FARMING_KIT, player)


def has_t1_water(state, player):
    return (
        state.has_any(["Water Intake (Forged Iron)", "Water Intake (Cloutium)", "Water Intake (Corestone)"], player)
        and state.has_any(["Pipe (Forged Iron)", "Pipe (Cloutium)", "Pipe (Corestone)"], player)
    )


def has_t2_water(state, player):
    return (
        state.has_any(["Water Intake (Cloutium)", "Water Intake (Corestone)"], player)
        and state.has_any(["Pipe (Cloutium)", "Pipe (Corestone)"], player)
    )


def has_t3_water(state, player):
    return (
        state.has("Water Intake (Corestone)", player)
        and state.has("Pipe (Corestone)", player)
    )


def has_repair(state, player):
    return state.has_any(["Repair Toolkit", "Spanner"], player)


def has_conveyor_turn(state, player):
    return state.has_any(["Conveyor (Left)", "Conveyor (Right)"], player)


def has_t1_mining(state, player):
    return (
        state.has_all(["Drill (Forged Iron)", "Harvester (Forged Iron)"], player)
        and has_t1_water(state, player)
        and has_repair(state, player)
    )


def has_t2_mining(state, player):
    return (
        state.has_all(["Drill (Cloutium)", "Harvester (Cloutium)"], player)
        and has_t2_water(state, player)
        and has_repair(state, player)
    )


def has_t3_mining(state, player):
    return (
        state.has_all([
            "Drill (Corestone)",
            "Harvester (Corestone)",
            "Water Filter",
            "Conveyor (Straight)",
            "Logic Spanner Hurler",
            "Logic Durability Reader",
            "Logic Flip Hook",
            "Logic Straight Cable",
            "Logic Elbow Cable",
            "Repair Toolkit",
        ], player)
        and has_t3_water(state, player)
        and has_conveyor_turn(state, player)
    )


def set_rules(world, player):
    resources = [
        ("Iron", "Harvest", [(1, 100, "manual"), (101, 450, "t1"), (451, 750, "t2"), (751, 1000, "t3")]),
        ("Gold", "Harvest", [(1, 80, "manual"), (81, 400, "t1"), (401, 700, "t2"), (701, 1000, "t3")]),
        ("Shard", "Harvest", [(1, 25, "manual"), (26, 200, "t1"), (201, 600, "t2"), (601, 1000, "t3")]),
        ("Corestone", "Harvest", [(1, 400, "t2"), (401, 1000, "t3")]),
        ("Cloutium", "Harvest", [(1, 5, "manual"), (6, 100, "t1"), (101, 500, "t2"), (501, 1000, "t3")]),
        ("Emerald", "Cut", [(1, 15, "manual"), (16, 150, "t1"), (151, 550, "t2"), (551, 1000, "t3")]),
        ("Sapphire", "Cut", [(1, 10, "manual"), (11, 100, "t1"), (101, 500, "t2"), (501, 1000, "t3")]),
        ("Ruby", "Cut", [(1, 40, "t1"), (41, 350, "t2"), (351, 1000, "t3")]),
        ("Onyx", "Cut", [(1, 200, "t2"), (201, 1000, "t3")]),
    ]

    # 1. Ores & Gems Rules
    for res_name, action, ranges in resources:
        for step in range(10, 1001, 10):
            tier = "manual"
            for start, end, t in ranges:
                if start <= step <= end:
                    tier = t
                    break
            loc = world.get_location(f"{action} {step} {res_name}")
            if tier == "t1":
                add_rule(loc, lambda state: has_t1_mining(state, player))
            elif tier == "t2":
                add_rule(loc, lambda state: has_t2_mining(state, player))
            elif tier == "t3":
                add_rule(loc, lambda state: has_t3_mining(state, player))

    # 2. Crafting (Sell) Rules
    craft_items = ["Axe", "Dagger", "Necklace", "Ring", "Sword"]
    for metal in ["Iron", "Gold"]:
        for c_item in craft_items:
            for qty in [25, 50]:
                add_rule(world.get_location(f"Sell {qty} {metal} {c_item}"), lambda state: has_t1_mining(state, player))

    for c_item in craft_items:
        add_rule(world.get_location(f"Sell 1 Cloutium {c_item}"), lambda state: has_t1_mining(state, player))
        add_rule(world.get_location(f"Sell 5 Cloutium {c_item}"), lambda state: has_t1_mining(state, player))
        for qty in [10, 25, 50]:
            add_rule(world.get_location(f"Sell {qty} Cloutium {c_item}"), lambda state: has_t2_mining(state, player))

        add_rule(world.get_location(f"Sell 1 Corestone {c_item}"), lambda state: has_t2_mining(state, player))
        add_rule(world.get_location(f"Sell 5 Corestone {c_item}"), lambda state: has_t2_mining(state, player))
        for qty in [10, 25]:
            add_rule(
                world.get_location(f"Sell {qty} Corestone {c_item}"),
                lambda state: state.has_all(["Drill (Corestone)", "Harvester (Corestone)"], player)
                and has_t3_water(state, player)
                and has_repair(state, player)
            )
        add_rule(world.get_location(f"Sell 50 Corestone {c_item}"), lambda state: has_t3_mining(state, player))

        for qty in [1, 5, 10, 25, 50]:
            add_rule(
                world.get_location(f"Sell {qty} Scrap {c_item}"),
                lambda state: state.has_any(["Smelter", "Furnace"], player) or has_t1_mining(state, player)
            )

    # 3. Guild Quest Rules
    for qty in [1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50]:
        add_rule(
            world.get_location(f"Complete {qty} Farming Quest(s)"),
            lambda state: has_farming_kit(state, player)
        )

    for qty in range(15, 31, 5):
        add_rule(world.get_location(f"Complete {qty} Prospecting Quest(s)"), lambda state: has_t1_mining(state, player))
        add_rule(world.get_location(f"Complete {qty} Farming Quest(s)"), lambda state: has_t1_water(state, player))
        add_rule(world.get_location(f"Complete {qty} Crafting Quest(s)"), lambda state: has_t1_mining(state, player))

    for qty in range(35, 51, 5):
        add_rule(world.get_location(f"Complete {qty} Prospecting Quest(s)"), lambda state: has_t2_mining(state, player))
        add_rule(
            world.get_location(f"Complete {qty} Farming Quest(s)"),
            lambda state: has_t1_water(state, player)
            and has_conveyor_turn(state, player)
            and state.has_any(["Logic Counter", "Logic Dual Equals", "Logic Repeater"], player)
        )
        add_rule(world.get_location(f"Complete {qty} Crafting Quest(s)"), lambda state: has_t2_mining(state, player))

    # 4. King's Quest Rules
    add_rule(
        world.get_location("Stage 2: The Royal Stew"),
        lambda state: has_farming_kit(state, player)
        and has_t1_water(state, player)
        and has_conveyor_turn(state, player)
        and state.has_any(["Logic Counter", "Logic Dual Equals", "Logic Repeater"], player)
    )
    add_rule(world.get_location("Stage 3: The Ceremonial Sword"), lambda state: has_t2_mining(state, player))
    add_rule(
        world.get_location("Stage 5: The Cloutium Ring"),
        lambda state: state.has_all(["Drill (Corestone)", "Harvester (Corestone)"], player)
        and has_t3_water(state, player)
        and has_repair(state, player)
    )