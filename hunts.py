
import aiohttp

SHARD_API = "https://api.trilleo.net/v1/skyblock/shards"
PRICE_API = "https://api.trilleo.net/v1/skyblock/prices"

# Average capture times with an Astral Huntrap
CAPTURE_TIMES = {
    "common": 5.0,
    "uncommon": 6.25,
    "rare": 7.5,
    "epic": 8.75,
    "legendary": 10.0
}

# Known shard pools and their official weights
HUNT_POOLS = {
    "Spring Shallows": {
        "SHARD_SOLAR": 75,
        "SHARD_SEPIALOT": 100,
        "SHARD_GOLDOLOT": 25,
        "SHARD_WATER_SNAKE": 50,
        "SHARD_HAGGARD": 100,
        "SHARD_BRINELING": 50,
        "SHARD_SPRAWL": 25
    },

    "Spring Depths": {
        "SHARD_EMBER": 50,
        "SHARD_SEPIALOT": 100,
        "SHARD_STINGRAY": 50,
        "SHARD_GOLDOLOT_SNAKE": 25,
        "SHARD_WATER_SNAKE": 50,
        "SHARD_TORRID": 100,
        "SHARD_SILKBREEZE": 25,
        "SHARD_GIANT_ISOPOD": 10
    },

    "BackWater Bayou": {
        "SHARD_DUMPSTER_DIVER": 2000,
        "SHARD_BAYOU_SLUDGE": 1000,
        "SHARD_ALLIGATOR": 500,
        "SHARD_TITANOBOA": 100,
    },
}

# Fetch shard rarities and current Bazaar prices
async def get_hunt_data():
    """Fetch shard rarities and current Bazaar prices."""

    async with aiohttp.ClientSession() as session:
        async with session.get(SHARD_API) as response:
            if response.status != 200:
                raise Exception("Could not retrieve shard data.")

            shard_data = await response.json()

        async with session.get(PRICE_API) as response:
            if response.status != 200:
                raise Exception("Could not retrieve Bazaar prices.")

            price_data = await response.json()

    rarities = {
        item["id"]: item["rarity"].lower()
        for item in shard_data.get("items", [])
    }

    prices = {
        item["id"]: item["bid"]
        for item in price_data.get("items", [])
        if item.get("bid") is not None
    }

    return rarities, prices

# Calculate expected coins per Astral Huntrap for each location
async def calculate_hunt_profits():
    """Rank locations by expected coins per Astral Huntrap."""

    rarities, prices = await get_hunt_data()

    results = []

    for location, shards in HUNT_POOLS.items():
        total_weight = 0
        expected_value = 0
        expected_time = 0
        missing = []

        for shard_id, weight in shards.items():
            rarity = rarities.get(shard_id)
            price = prices.get(shard_id)

            if rarity not in CAPTURE_TIMES or price is None:
                missing.append(shard_id)
                continue

            total_weight += weight
            probability = weight
            expected_value += probability * price
            expected_time += (
                probability * CAPTURE_TIMES[rarity]
            )

        if total_weight == 0:
            continue

        average_value = expected_value / total_weight
        average_time = expected_time / total_weight

        coins_per_hour = average_value / average_time

        results.append({
            "location": location,
            "coins_per_trap": average_value,
            "hours_per_catch": average_time,
            "coins_per_hour": coins_per_hour,
            "missing": missing
        })

    return sorted(
        results,
        key=lambda result: result["coins_per_hour"],
        reverse=True
    )