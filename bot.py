# Nessesary imports
import os
import discord
from discord import app_commands
from dotenv import load_dotenv
from hypixel import get_profiles, get_uuid

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")

# Initializes the bot with the necessary intents and command tree
class SkyblockBot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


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


bot.run(TOKEN)