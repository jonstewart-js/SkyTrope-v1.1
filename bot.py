# Nessesary imports
import os
import discord
from discord import app_commands
from dotenv import load_dotenv
from hypixel import get_profiles, get_uuid
from hunts import calculate_hunt_profits

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

# Initializes the bot with the necessary intents and command tree
class SkyblockBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        synced = await self.tree.sync()
        print(f"Successfully synced {len(synced)} commands:")
        for command in synced:
            print(f"- /{command.name}")


bot = SkyblockBot()

# Command to look up a player's SkyBlock profiles based on user-provided username
@bot.tree.command(
    name="profiles",
    description="Look up a player's SkyBlock profiles"
)
@app_commands.describe(username="Minecraft username")
async def profiles(interaction: discord.Interaction, username: str):
    await interaction.response.defer()

    # Convert username to UUID
    uuid = await get_uuid(username)

    if uuid is None:
        await interaction.followup.send(
            f"Could not find Minecraft player: {username}"
        )
        return

    # Retrieve Hypixel profiles
    data = await get_profiles(uuid)

    if data is None:
        await interaction.followup.send(
            "Unable to retrieve profiles. Check the Hypixel API."
        )
        return

    if not data:
        await interaction.followup.send(
            f"{username} doesn't have any SkyBlock profiles."
        )
        return

    embed = discord.Embed(
        title=f"{username}'s SkyBlock Profiles",
        description=f"Profiles found: {len(data)}",
        color=discord.Color.blue()
    )

    for profile in data:
        name = profile.get("cute_name", "Unknown")
        selected = profile.get("selected", False)

        embed.add_field(
            name=name,
            value=f"Selected: {'Yes' if selected else 'No'}",
            inline=True
        )

    await interaction.followup.send(embed=embed)

# Command to calculate and display the most profitable Astral Huntrap locations
@bot.tree.command(
    name="hunts",
    description="Find the most profitable Astral Huntrap locations"
)
async def hunts(interaction: discord.Interaction):
    await interaction.response.defer()

    try:
        results = await calculate_hunt_profits()

        if not results:
            await interaction.followup.send(
                "No hunting locations could be calculated."
            )
            return

        embed = discord.Embed(
            title="Astral Huntrap Profit Rankings",
            description="Ranked by expected Bazaar sell value per hour, per trap.",
            color=discord.Color.gold()
        )

        for index, result in enumerate(results, start=1):
            value = (
                f"**Expected coins per catch:** "
                f"{result['coins_per_trap']:,.0f}\n"
                f"**Average catch time:** "
                f"{result['hours_per_catch']:.2f} hours\n"
                f"**Expected coins/hour:** "
                f"{result['coins_per_hour']:,.0f}"
            )

            if result["missing"]:
                value += (
                    f"\nMissing prices/data: "
                    f"{len(result['missing'])} shards"
                )

            embed.add_field(
                name=f"#{index} - {result['location']}",
                value=value,
                inline=False
            )

        await interaction.followup.send(embed=embed)

    except Exception as error:
        print("Hunt calculation error:", error)
        await interaction.followup.send(
            "Couldn't calculate hunt profits. Try again later."
        )



bot.run(TOKEN)