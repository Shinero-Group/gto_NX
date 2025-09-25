\
import os, time
from dotenv import load_dotenv
from interpreter import interpreter  # Open-Interpreter
from tools.img_gen import generate_image
from tools.web_auto import fill_form, open_url
from tools.discord_setup import ensure_discord_bot
from tools.telegram_setup import ensure_telegram_bot

load_dotenv()

LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1:8b")
LLM_HOST  = os.getenv("LLM_HOST", "http://localhost:11434")

# Open-Interpreter nustatymai
interpreter.llm.model = LLM_MODEL
interpreter.llm.api_base = LLM_HOST
interpreter.auto_run = True
interpreter.max_output = 2000
interpreter.system_message = """
Tu esi 'BossAgent' – vietinis agentas. Gali:
- kurti/redaguoti failus, vykdyti Python/PowerShell
- automatizuoti naršyklę (Playwright per tools.web_auto)
- generuoti paveiksliukus (tools.img_gen -> ComfyUI API)
- kurti/atnaujinti Discord/Telegram botus
Kai reikia naršyklės veiksmų, kviesk tools.web_auto.* funkcijas.
Kiekvienos užduoties pabaigoje išvesk TRUMPA santrauką.
Nenaudok jokių nelegalių metodų; CAPTCHA/2FA palik vartotojui.
"""

def route(task: str):
    t = task.lower()
    if any(k in t for k in ["banner", "paveiksli", "fotk", "image", "thumbnail", "nuotrauk"]):
        out_path = generate_image(task)
        return f"OK. Atvaizdas sugeneruotas: {out_path}"

    if "discord" in t and any(k in t for k in ["sukur", "setup", "bot", "kanal", "roles"]):
        ensure_discord_bot()
        return "OK. Discord botas paruoštas/atnaujintas (žiūrėk ./bots/discord/)."

    if "telegram" in t and any(k in t for k in ["sukur", "setup", "bot", "kanal"]):
        ensure_telegram_bot()
        return "OK. Telegram botas paruoštas/atnaujintas (žiūrėk ./bots/telegram/)."

    if any(k in t for k in ["užregistruok", "signup", "register", "pildyk formą", "registracij"]):
        open_url("https://example.com/register")
        fill_form({
            "email": "tavo@pastas.lt",
            "password": "SaugusSlaptazodis123!",
        })
        return "Atidariau registracijos langą ir užpildžiau laukus. Patvirtink CAPTCHA rankiniu būdu."

    # Kitoms užduotims – suteikiame Open-Interpreter laisvę
    result = interpreter.chat(task)
    return result

if __name__ == "__main__":
    print("BossAgent paleistas. Įvesk užduotį ('exit' išeiti).")
    while True:
        try:
            task = input("> ")
        except EOFError:
            break
        if task.strip().lower() in ["exit", "quit"]:
            break
        try:
            print(route(task))
        except Exception as e:
            print("Klaida:", e)
