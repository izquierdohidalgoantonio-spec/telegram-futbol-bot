import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes


API_KEY = os.getenv("APIFOOTBALL_KEY")        # API-Football (api-sports)
BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")       # Token del bot de Telegram


def get_today_madrid() -> str:
    return datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")


def fetch_fixtures(date_yyyy_mm_dd: str):
    url = "https://v3.football.api-sports.io/fixtures"
    headers = {"x-apisports-key": API_KEY}
    params = {"date": date_yyyy_mm_dd, "timezone": "Europe/Madrid"}
    r = requests.get(url, headers=headers, params=params, timeout=25)
    r.raise_for_status()
    data = r.json()
    return data.get("response", [])


def format_fixtures(fixtures, limit: int = 20) -> str:
    if not fixtures:
        return "No hay partidos hoy."

    lines = ["⚽ Partidos de hoy (hora Madrid):", ""]
    for f in fixtures[:limit]:
        league = f["league"]["name"]
        home = f["teams"]["home"]["name"]
        away = f["teams"]["away"]["name"]
        # fecha ISO, cogemos HH:MM
        kick_iso = f["fixture"]["date"]
        hora = kick_iso[11:16] if isinstance(kick_iso, str) and len(kick_iso) >= 16 else "??:??"
        lines.append(f"{league} — {home} vs {away} ({hora})")

    if len(fixtures) > limit:
        lines.append("")
        lines.append(f"…y {len(fixtures) - limit} más.")

    return "\n".join(lines)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot activo. Usa /hoy para ver los partidos de hoy.")


async def hoy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not API_KEY:
        await update.message.reply_text("Falta APIFOOTBALL_KEY en variables/secretos.")
        return
    if not BOT_TOKEN:
        await update.message.reply_text("Falta TELEGRAM_TOKEN en variables/secretos.")
        return

    today = get_today_madrid()
    try:
        fixtures = fetch_fixtures(today)
        texto = format_fixtures(fixtures, limit=20)
        await update.message.reply_text(texto)
    except requests.HTTPError as e:
        await update.message.reply_text(f"Error HTTP llamando a la API: {e}")
    except Exception as e:
        await update.message.reply_text(f"Error inesperado: {e}")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("hoy", hoy))
    app.run_polling()


if __name__ == "__main__":
    main()
