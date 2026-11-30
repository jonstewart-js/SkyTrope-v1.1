# Necessary imports
import os
import aiohttp
from dotenv import load_dotenv

load_dotenv()

# Retrieves the Hypixel API key from environment variables and sets the base URL for the
# Hypixel API
HYPIXEL_API_KEY = os.getenv("HYPIXEL_API_KEY")
BASE_URL = "https://api.hypixel.net/v2"

# Function to convert a player's username to their UUID using the Mojang API

async def get_uuid(username):
    url = f"https://api.mojang.com/users/profiles/minecraft/{username}"

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url) as response:
                if response.status == 404:
                    return None

                if response.status != 200:
                    print("Mojang API error:", response.status)
                    return None

                data = await response.json()
                return data.get("id")

        except aiohttp.ClientError as error:
            print("Mojang connection error:", error)
            return None


# Function to get a player's SkyBlock profiles based on their UUID
async def get_profiles(uuid):
    headers = {
        "API-Key": HYPIXEL_API_KEY
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{BASE_URL}/skyblock/profiles",
            params={"uuid": uuid},
            headers=headers
        ) as response:

            if response.status != 200:
                return None

            data = await response.json()

            if not data.get("success"):
                return None

            return data.get("profiles")