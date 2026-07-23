import requests
import discord
import logic

from dotenv import load_dotenv # type: ignore 
from os import getenv
from discord import app_commands

# region Bot Setup
# Just in case I decide to change the name later
BOT_NAME: str = "LeylaBot"
BASE_LOGIN_URL: str = "https://api.dive.moe/login"
BASE_API_URL: str = "https://api.dive.moe/v1"
DEVELOPMENT: bool = False

# File is running locally
if __name__ == "__main__":
    load_dotenv()
    DEVELOPMENT = True

class Bot(discord.Client):
    def __init__(self, *, intents: discord.Intents):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        if DEVELOPMENT:
            self.tree.copy_global_to(guild=discord.Object(id=getenv("DEV_GUILD_ID", "")))
            print("Copied commands to development server")
        
        await self.tree.sync()
        print(f"Logged in as {self.user} with id {self.user.id}")

intents = discord.Intents.default()
client = Bot(intents=intents)

# endregion

# region Helper Functions
async def __send_embed(interaction: discord.Interaction, title: str, desc: str="", ephemeral: bool=False, color: int=0x008000) -> None:
    embed=discord.Embed(color=color)
    embed.add_field(name=title, value=desc, inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=ephemeral)

async def __send_error_embed(interaction: discord.Interaction, title: str, desc: str="", ephemeral=True) -> None:
    await __send_embed(interaction, color=0xff0000, title=title, desc=desc, ephemeral=ephemeral)

# endregion

# region Bot Commands
@client.tree.command(name="login", description="Log into your Music Diver account")
@app_commands.describe(username="Your NESiCA.net ID", password="Your NESiCA.net Password")
async def login(interaction: discord.Interaction, username: str, password: str) -> None:
    if not isinstance(interaction.channel, discord.DMChannel):
        await __send_error_embed(interaction, title="Invalid location", desc=f"Please use this command in {BOT_NAME}'s DMs")
        return

    if logic.is_signed_in(interaction.user.id):
        await __send_error_embed(interaction, title="Already Signed In", desc="Please sign out first if you wish to sign in again")
        return
    
    body: dict = {
        "nesicaId": username,
        "password": password
    }
    resp = requests.post(BASE_LOGIN_URL, json=body)
    if resp.status_code != 200:
        await __send_error_embed(interaction, title="Login Failed!", desc="Please check your login credentials.", ephemeral=False)
        return

    try:
        json: dict = resp.json()
        user: dict = json["user"]
        card: str = user["card"]
        cookie: str = json["cookie"]

        if logic.save_user(userId=interaction.user.id, card=card, cookie=cookie):
            await __send_embed(interaction, title="Successfully logged in!", desc=f"Welcome, {user["name"]}", color=0x008000)
        else:
            await __send_error_embed(interaction, title="Failed to save information to database", desc="Please try again in a few minutes")
    except Exception as e:
        print(e)
        await __send_error_embed(interaction, title="An error occured retrieving account details", desc="Please try again in a minute", ephemeral=False)

@client.tree.command(name="signout", description=f"Sign out of your NESiCA.net account. Also deletes your {BOT_NAME} stored data.")
async def signout(interaction: discord.Interaction):
    if logic.delete_user(interaction.user.id):
        await __send_embed(interaction, title="Successfully logged out")
        return

    await __send_error_embed(interaction, title="Failed to log out", desc="Wait a minute then try again.")

@client.tree.command(name="diver", description="See detailed information about your account, including your scores.")
async def diver(interaction: discord.Interaction) -> None:
    card: str | None = logic.get_card_id(interaction.user.id)
    if card == None:
        await __send_error_embed(interaction, title="You need to be signed in to use this command.", desc=f"Type /login in your DMs with {BOT_NAME}")
        return
    
    URI: str = f"{BASE_API_URL}/users/{card}"
    resp = requests.get(URI)

    # User doesn't exist in system/error occured when retrieving information
    if resp.status_code != 200:
        await __send_error_embed(interaction, title="Error retrieving user data", desc="Please try again later.")
        return

    json: dict = resp.json()
    user: dict = json.get("user", {})

    # response came back OK from API, but user information was malformed/missing somehow
    if user == {}:
        await __send_error_embed(interaction, title="An error occured when reading the user data", desc="Please wait a few minutes and try again")

    msg: str = f"{user.get("name")} ({user.get("title", {}).get("name")}): Rated {user.get("rate")} | Class {user.get("class")}\n"
    msg += "-------Rated Songs------- \n"

    for song in user.get("ratedScores", {}):
        # TODO - change from song id to song name somehow
        # TODO - get score information from "scores" (figure out faster way than O(n^2)?)
        # TODO - make response pretty instead of plaintext
        chartId: str = song.get("chart", {}).get("_id")
        msg += f"{chartId}- Rate: {song.get("rate")}\n"
    
    await interaction.response.send_message(msg)

# endregion




# Start the bot
try:
    client.run(getenv("BOT_TOKEN", ""))
except Exception as e:
    print("Error starting bot")
    print(e)