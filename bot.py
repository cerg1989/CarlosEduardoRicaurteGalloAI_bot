import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

load_dotenv()
from memoria import obtener, guardar

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("MODEL", "deepseek/deepseek-r1-0528:free")

SYSTEM_PROMPT = (
    "Eres CarlosEduardoRicaurteGalloAI, un asistente útil, preciso y en español."
)

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = update.message.text
    chat_id = str(update.effective_chat.id)
    historial = obtener(chat_id)

    historial.append({
        "role": "user",
        "content": mensaje
    })

    try:
        respuesta = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *historial
                ],
            },
            timeout=60,
        )

        respuesta.raise_for_status()
        data = respuesta.json()

        texto = data["choices"][0]["message"]["content"]

    except Exception as e:
        texto = f"Error: {e}"

    historial.append({
        "role": "assistant",
        "content": texto
    })

    guardar(chat_id, historial)

    await update.message.reply_text(texto)

app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, responder)
)

print("🤖 CarlosEduardoRicaurteGalloAI iniciado.")

app.run_polling()
