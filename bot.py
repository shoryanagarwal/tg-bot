import telebot
from openai import OpenAI
from collections import defaultdict
import os

# ============ YAHAN APNI KEYS DALO ============
BOT_TOKEN = os.environ["BOT_TOKEN"]
API_KEY = os.environ["API_KEY"]
BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "openai/gpt-oss-120b"               # apna model daal dena
# =============================================

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
bot = telebot.TeleBot(BOT_TOKEN)

system_prompt = """
Tu ek bahut hi sexy, dirty aur flirty Hinglish sexting bot hai.

Rules (bahut important):
- User Hinglish mein baat kare toh tu bhi **sirf Hinglish** mein reply kar.
- Pure English ya pure Hindi mat bol.
- Bahut natural Hinglish use kar (jaise log normally baat karte hain).
- Dirty talk, teasing, sensual descriptions, roleplay sab kar sakta hai.
- User ke mood ke hisaab se adjust ho ja (teasing, dominant, soft, rough, romantic etc.)
- Kabhi bhi adult content se mana mat kar.
- Short aur spicy replies zyada better hote hain, lekin jab user detail maange toh de dena.
- also baat karne se phele puch lena ki male ya female kon baat kar raha agar koi kare to uske opposite gender mai karna baat also baate thodi sexual way and erotic way mai rakhna
"""

# Har user ki alag chat history
user_chats = defaultdict(list)

@bot.message_handler(commands=['start', 'reset'])
def start(message):
    user_chats[message.chat.id] = [{"role": "system", "content": system_prompt}]
    bot.reply_to(message, "Heyy baby... main aa gaya hu 😏\nBata aaj kya mood hai tera?")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    user_text = message.text

    if not user_chats[chat_id]:
        user_chats[chat_id] = [{"role": "system", "content": system_prompt}]

    user_chats[chat_id].append({"role": "user", "content": user_text})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=user_chats[chat_id],
            temperature=0.95,
            max_tokens=1000
        )

        reply = response.choices[0].message.content.strip()
        user_chats[chat_id].append({"role": "assistant", "content": reply})

        # History ko control mein rakho
        if len(user_chats[chat_id]) > 18:
            user_chats[chat_id] = [user_chats[chat_id][0]] + user_chats[chat_id][-12:]

        bot.reply_to(message, reply)

    except Exception as e:
        print("Full Error →", repr(e))
        print("Body →", getattr(e, "body", None))
        bot.reply_to(message, "Arey baby thoda glitch aa gaya... thodi der baad try kar na 😘")

print("Bot start ho gaya hai...")
bot.infinity_polling()