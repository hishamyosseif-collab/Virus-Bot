import discord import os
from discord.ext import commands
from discord.ui import Button, View, Select

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ⚠️ إعداداتك الخاصة
TOKEN = os.getenv("TOKEN")
LOGS_CHANNEL_ID = 1482208592068214834  # حط آيدي روم اللوق هنا
SUPPORT_ROLE_NAME = "˚₊·-͟͟͞🔱〡طاقم الادارة" 
class TicketTypeSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="دعم فني", description="للمشاكل التقنية", emoji="🛠️"),
            discord.SelectOption(label="شكوى", description="لتقديم شكوى ضد لاعب", emoji="🚫"),
            discord.SelectOption(label="استفسار", description="سؤال عام عن السيرفر", emoji="❓"),
        ]
        super().__init__(placeholder="اختر نوع التذكرة...", options=options, custom_id="ticket_type")

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        user = interaction.user
        ticket_type = self.values[0]

        category = discord.utils.get(guild.categories, name="تذاكر")
        if not category: category = await guild.create_category("تذاكر")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
        
        support_role = discord.utils.get(guild.roles, name=SUPPORT_ROLE_NAME)
        if support_role:
            overwrites[support_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

        channel = await guild.create_text_channel(
            name=f"{ticket_type}-{user.name}",
            category=category,
            overwrites=overwrites
        )

        # رسالة داخل التذكرة مع زر الاستلام
        embed = discord.Embed(title=f"تذكرة: {ticket_type}", description=f"أهلاً {user.mention}، انتظر الدعم بيجيك.", color=discord.Color.green())
        await channel.send(embed=embed, view=TicketControlView())
        
        # اللوق (Logs)
        logs_channel = bot.get_channel(LOGS_CHANNEL_ID)
        if logs_channel:
            log_embed = discord.Embed(title="تذكرة جديدة", description=f"المستخدم: {user.mention}\nالنوع: {ticket_type}\nالروم: {channel.mention}", color=discord.Color.blue())
            await logs_channel.send(embed=log_embed)

        await interaction.response.send_message(f"تم فتح تذكرتك: {channel.mention}", ephemeral=True)

class TicketControlView(View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="استلام التذكرة", style=discord.ButtonStyle.blurple, custom_id="claim_ticket")
    async def claim(self, interaction: discord.Interaction, button: Button):
        support_role = discord.utils.get(interaction.guild.roles, name=SUPPORT_ROLE_NAME)
        if support_role not in interaction.user.roles:
            return await interaction.response.send_message("هذا الزر للإدارة فقط!", ephemeral=True)
        
        button.disabled = True
        button.label = f"استلمها: {interaction.user.name}"
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"قام {interaction.user.mention} باستلام التذكرة لمساعدتك!")

    @discord.ui.button(label="إغلاق", style=discord.ButtonStyle.red, custom_id="close_ticket")
    async def close(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message("سيتم إغلاق التذكرة...")
        await interaction.channel.delete()

class MainView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketTypeSelect())

@bot.event
async def on_ready():
    print(f"تم تشغيل: {bot.user}")

@bot.command()
async def panel(ctx):
    embed = discord.Embed(title="الـــدعـــــم الفـــــنـــي", description="""هنا تقدر تحل مشاكلك

▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬
1 | الدعم الفني
2 | شكوة 
3 | استفسار
▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬

سيتم الرد عليك باسرع وقت:""", color=discord.Color.blue())
    await ctx.send(embed=embed, view=MainView())

bot.run os.getenv("TOKEN")