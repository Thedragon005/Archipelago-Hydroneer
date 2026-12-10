BASE_OFFSET = 110000
LOCATION_OFFSET = 1100

# Deepest region level in regions.json and the highest gear level the game goes to
#MAX_GEAR_LEVEL = 33

# Id space reserved per shop has to stay in sync with the ranges of LocationPerShop and ExtraLocationPerShop
MAX_SHOP_SLOT = 8

# Shop get their own range so adding a location never shifts ID. (unless if we have more than 10k location which is huge)
SHOP_ID_BASE = 10_000

# Reserved even if shop don't have fight / extra items
SHOP_ID_RESERVED = MAX_SHOP_SLOT * 2 + 1

# Shops whose slots are always EXCLUDED
# Noco : can disappear after finishing FW
#EXCLUDED_SHOPS = frozenset({"Noco"})
EXCLUDED_SHOPS = frozenset({""})

# goal name -> region that has to be reachable to win
GOAL_REGIONS = {
    "kings_quest": "King's Quest - Top Floor",
    #"relic_hunt": "Relics",
}

# A goal that stops before the endgame caps what gear level the pool can hold
# The goals not listed here go up to MAX_GEAR_LEVEL (which is 33)
#GOAL_LEVEL_CAPS = {
#    "paintress": 15,
#    "curator": 16,
#    "clea": 28,
#}