import os
import json
import asyncio
import datetime
from io import BytesIO
import qrcode
import discord
from discord.ext import commands
from discord.ui import View, Button
from dotenv import load_dotenv

# --- Load environment variables ---
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
INVENTORY_FILE = "inventory.json"
ADMIN_ROLE_NAME = "SellerAdmin"

if not DISCORD_TOKEN:
    print("Please set DISCORD_TOKEN in .env")
    exit(1)

# --- Bot setup ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# --- Inventory helpers ---
def load_inventory():
    if not os.path.exists(INVENTORY_FILE):
        return {}
    try:
        with open(INVENTORY_FILE, "r", encoding="utf-8") as f:
            data = f.read().strip()
            if not data:
                return {}
            return json.loads(data)
    except json.JSONDecodeError:
        return {}

def save_inventory(inv):
    with open(INVENTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(inv, f, ensure_ascii=False, indent=2)

def allocate_code(product_id):
    inv = load_inventory()
    if product_id not in inv:
        return None
    for item in inv[product_id]:
        if not item.get("used"):
            item["used"] = True
            save_inventory(inv)
            return item["code"]
    return None

# --- Admin command to add codes ---
@bot.command(name="add")
@commands.has_role(ADMIN_ROLE_NAME)
async def add_code(ctx, product_id: str, code: str):
    inv = load_inventory()
    inv.setdefault(product_id, []).append({"code": code, "used": False})
    save_inventory(inv)
    await ctx.send(f"✅ Added code for product `{product_id}`.")

# --- Product Buttons ---
class ProductView(View):
    def __init__(self, product_id):
        super().__init__(timeout=None)
        self.product_id = product_id

    @discord.ui.button(label="Check Stock", style=discord.ButtonStyle.primary)
    async def check_stock_button(self, interaction: discord.Interaction, button: Button):
        inv = load_inventory()
        available = sum(1 for item in inv.get(self.product_id, []) if not item.get("used"))
        await interaction.response.send_message(
            f"📦 Stock for `{self.product_id}`: {available}", ephemeral=True
        )
        await asyncio.sleep(30)
        await interaction.delete_original_response()

    @discord.ui.button(label="Buy", style=discord.ButtonStyle.success)
    async def buy_button(self, interaction: discord.Interaction, button: Button):
        payment_url = f"https://your-payment-page.com/pay?product={self.product_id}&user={interaction.user.id}"
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(payment_url)
        qr.make(fit=True)
        img = qr.make_image(fill="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        file = discord.File(fp=buffer, filename="payment_qr.png")
        embed = discord.Embed(
            title=f"💰 Buy {self.product_id}",
            description="Scan the QR code to pay",
            color=0xF1C40F
        )
        embed.set_image(url="attachment://payment_qr.png")
        await interaction.response.send_message(embed=embed, file=file, ephemeral=True)
        await asyncio.sleep(60)
        await interaction.delete_original_response()

# --- Command to show products with buttons ---
@bot.command(name="products")
async def products(ctx):
    inv = load_inventory()
    if not inv:
        await ctx.send("No products available!")
        return
    for product_id in inv:
        embed = discord.Embed(title=f"Product: {product_id}", color=0x3498DB)
        view = ProductView(product_id)
        await ctx.send(embed=embed, view=view)

# --- Bot ready event ---
@bot.event
async def on_ready():
    print(f"Bot ready. Logged in as {bot.user}")

bot.run(DISCORD_TOKEN)
