import disnake
from disnake.ext import commands
from datetime import timedelta

# Настройка интентов (разрешений). Используем все для работы on_member_join/remove
intents = disnake.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# --- Настройки каналов (ОЧЕНЬ ВАЖНО: Замени на свои ID!) ---
WELCOME_CHANNEL_ID = 1444973780207272070
FAREWELL_CHANNEL_ID = 1444973813438746694
token ="MTE0NTQ2MTcwMzY3MzM4MDg5NQ.GrDjTI.hKvQM7N3SlhKsIyeNf8OJ_-mLPRY3iD2vuayA8"


# ------------------------------------------------

@bot.event
async def on_ready():
    print(f"Бот успешно подключен как {bot.user} (ID: {bot.user.id})")
    print("Автоматические уведомления и команды модерации активированы.")

    # УДАЛИ СТРОКУ, КОТОРАЯ ВЫЗЫВАЕТ ОШИБКУ:
    # await bot.sync_all_commands()

    print("------")

@bot.event
async def on_member_join(member: disnake.Member):
    channel = bot.get_channel(WELCOME_CHANNEL_ID)

    if channel:
        # Новогоднее приветствие
        welcome_message = (
            f"🎄 Добро пожаловать, {member.mention}! "
            f"Рады тебя приветствовать семье **{member.guild.name}**! "
            f"Теперь нас {len(member.guild.members)}. 🎁"
        )
        await channel.send(welcome_message)


@bot.event
async def on_member_remove(member: disnake.Member):
    channel = bot.get_channel(FAREWELL_CHANNEL_ID)

    if channel:
        # Сообщение о выходе
        farewell_message = (
            f"😢 Жаль, но участник **{member.display_name}** ({member.name}) "
            f"покинул нашу семью."
        )
        await channel.send(farewell_message)


# 1. КОМАНДА /MUTE (ТАЙМАУТ)
@bot.slash_command(description="Выдает таймаут (мут) участнику.")
@commands.default_member_permissions(moderate_members=True)
async def mute(
        ctx: disnake.ApplicationCommandInteraction,
        member: disnake.Member,
        # Аргумент 1: Число длительности. Ограничено от 1 до 28 дней в минутах.
        duration_value: commands.Range[int, 1, 40320] = commands.Param(
            1,  # Значение по умолчанию: 1
            description="Длительность таймаута (число). Макс. 28 дней."
        ),
        # Аргумент 2: Единица измерения с выбором (choices)
        duration_unit: str = commands.Param(
            "минут",
            description="Единица измерения: минут, часов или дней.",
            choices=["минут", "часов", "дней"]  # Пользователь увидит эти варианты
        ),
        reason: str = "Причина не указана"
):
    if member.guild_permissions.administrator:
        await ctx.send("Нельзя выдать таймаут администратору!", ephemeral=True)
        return

    # 1. Вычисляем объект timedelta на основе выбора пользователя
    if duration_unit == "часов":
        duration = timedelta(hours=duration_value)
    elif duration_unit == "дней":
        duration = timedelta(days=duration_value)
    else:  # "минут"
        duration = timedelta(minutes=duration_value)

    try:
        # Проверка, что таймаут не превышает лимит Discord (28 дней)
        if duration.total_seconds() > timedelta(days=28).total_seconds():
            await ctx.send("Длительность таймаута не может превышать 28 дней!", ephemeral=True)
            return

        await member.timeout(duration=duration, reason=reason)

        await ctx.send(
            f"🔇 Участнику **{member.display_name}** выдан таймаут на **{duration_value} {duration_unit}**. Причина: `{reason}`",
            ephemeral=False
        )

    except disnake.Forbidden:
        await ctx.send("У меня нет прав для выдачи таймаута этому участнику.", ephemeral=True)
    except Exception as e:
        await ctx.send(f"Произошла ошибка при выполнении команды: {e}", ephemeral=True)


# 2. КОМАНДА /BAN
@bot.slash_command(description="Банит участника с сервера.")
# ❗ Проверка: разрешить использовать команду только тем, у кого есть право "ban_members"
@commands.default_member_permissions(ban_members=True)
async def ban(
        ctx: disnake.ApplicationCommandInteraction,
        member: disnake.Member,
        reason: str = "Причина не указана"
):
    # Добавим дополнительную проверку, чтобы нельзя было забанить администратора.
    if member.guild_permissions.administrator:
        await ctx.send("Нельзя забанить администратора!", ephemeral=True)
        return

    try:
        await member.ban(reason=reason)

        await ctx.send(f"🔨 Участник **{member.display_name}** забанен с сервера. Причина: `{reason}`", ephemeral=False)

    except disnake.Forbidden:
        await ctx.send("У меня нет прав (Forbidden) для бана этого участника.", ephemeral=True)
    except Exception as e:
        await ctx.send(f"Произошла ошибка при выполнении команды: {e}", ephemeral=True)

# --- Запуск бота ---
# Твой токен вставлен сюда:
bot.run(token)