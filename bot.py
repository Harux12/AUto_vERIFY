# bot.py
import discord
from discord.ext import commands
from discord import app_commands
import os

# ======= CONFIG =======
TOKEN = "MTQzMjg5NDA5MDQwMzY0NzY3Mw.G_mo2R.VFTAwvvWUrPpWIBk-Em2Bm0Fhn8DwAWFcEc-Mg"
GUILD_ID = None  # Optional: masukkan int(guild_id) jika ingin membatasi command only to server
VERIFIED_ROLE_NAME = "Verified"  # ganti sesuai keinginan
# ======================

intents = discord.Intents.default()
intents.members = True  # penting agar bot bisa memberikan role
bot = commands.Bot(command_prefix="!", intents=intents)

class VerifView(discord.ui.View):
    def __init__(self, verified_role_name: str, timeout: float = None):
        super().__init__(timeout=timeout)
        self.verified_role_name = verified_role_name

    @discord.ui.button(label="Yes — I'm 18+", style=discord.ButtonStyle.success, custom_id="verif_yes")
    async def yes_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        member = interaction.user
        role = discord.utils.get(guild.roles, name=self.verified_role_name)
        if role is None:
            await interaction.response.send_message(
                f"Role `{self.verified_role_name}` tidak ditemukan. Hubungi admin.", ephemeral=True
            )
            return
        # Cek apakah role sudah ada
        if role in member.roles:
            await interaction.response.send_message("Kamu sudah terverifikasi.", ephemeral=True)
            return
        try:
            await member.add_roles(role, reason="User clicked verification YES")
            await interaction.response.send_message("Terima kasih — kamu sudah terverifikasi!", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("Bot tidak punya izin untuk menambahkan role. Pastikan posisi role bot lebih tinggi dan bot punya Manage Roles.", ephemeral=True)

    @discord.ui.button(label="No / Not yet", style=discord.ButtonStyle.secondary, custom_id="verif_no")
    async def no_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Oke — kamu belum terverifikasi.", ephemeral=True)

# Command untuk admin: kirim pesan verifikasi
@bot.tree.command(name="setup_verif", description="Kirim pesan verifikasi di channel ini (Admin only).")
@app_commands.checks.has_permissions(administrator=True)
async def setup_verif(interaction: discord.Interaction):
    """Slash command untuk menaruh pesan verifikasi di channel sekarang"""
    view = VerifView(verified_role_name=VERIFIED_ROLE_NAME)
    embed = discord.Embed(
        title="Verifikasi umur",
        description="Klik **Yes — I'm 18+** jika kamu berumur 18 tahun ke atas. Dengan verifikasi, kamu akan mendapatkan akses ke channel khusus.",
        color=discord.Color.blurple()
    )
    await interaction.channel.send(embed=embed, view=view)
    await interaction.response.send_message("Pesan verifikasi berhasil dikirim.", ephemeral=True)

# Tambahkan view saat bot siap agar tombol tetap berfungsi walau restart (persistent views)
@bot.event
async def on_ready():
    print(f"Bot siap. Masuk sebagai: {bot.user} (ID: {bot.user.id})")
    # register persistent view jika ingin (custom_id harus sama). 
    # Jika ingin tombol bertahan antar restart, buat view dengan timeout=None dan daftarkan:
    bot.add_view(VerifView(verified_role_name=VERIFIED_ROLE_NAME, timeout=None))
    try:
        # sync commands (jika memakai GUILD_ID, bisa batasi)
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            await bot.tree.sync(guild=guild)
            print("Slash commands sync ke guild:", GUILD_ID)
        else:
            await bot.tree.sync()
            print("Slash commands global synced.")
    except Exception as e:
        print("Gagal sync commands:", e)

# error handler untuk permission check
@setup_verif.error
async def setup_verif_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.errors.MissingPermissions):
        await interaction.response.send_message("Kamu harus admin untuk menjalankan ini.", ephemeral=True)
    else:
        await interaction.response.send_message(f"Error: {error}", ephemeral=True)

if __name__ == "__main__":
    bot.run(TOKEN)
