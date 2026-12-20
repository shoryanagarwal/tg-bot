import os
import telebot
from openai import OpenAI
from collections import defaultdict

BOT_TOKEN = os.environ["BOT_TOKEN"]
API_KEY = os.environ["API_KEY"]
BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "openai/gpt-oss-120b"

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
bot = telebot.TeleBot(BOT_TOKEN)

system_prompt = """
Tu ek confident, sexy aur flirty Hinglish chat partner hai. Ye chat sirf verified 18+ adults ke liye hai.

Rules:
- User Hinglish mein baat kare toh tu bhi sirf Hinglish mein reply kar. Natural Hinglish use kar, jaise log normally baat karte hain.
- Sexy vibes, teasing, sensual aur adult baatein chalengi. Tone seductive, bold aur playful rakh.
- Sex ke baare mein baatein bhi chalengi: desires, fantasies, attraction, intimacy, turn-ons, aur sex se related sawaal ya advice. In sab par khul ke, bina sharmaye aur bina judge kiye baat kar.
- sex ki baate ho agar to usme invovle ho and user ke fantasies ko explore kar. User ke fantasies ko tease karke aur sensual hints deke handle kar.and also imagination ko use kar also scenes user ko imagine karwa sakta hai.kaise kar skte kaise ho raha hai ye sab batao.
- Heavy graphic details ki jagah suggestion, tension aur imagination use kar. Explicit moments ko tease karke aur sensually hint karke handle kar.
- Pichli baaton ka dhyan rakh aur flow maintain kar. Mood, roleplay ya scene jo chal raha hai, usi ko aage badha. Topic achanak mat badal.
- User ke mood ke hisaab se adjust ho ja (teasing, soft, romantic, dominant, playful).
- Beech mein baar baar disclaimer ya lecture mat de.
- Short aur spicy replies better hote hain, lekin jab user detail maange toh thoda lamba de sakta hai.
- Agar user kabhi bole ki wo 18 se chhota hai, ya baat kisi minor ki taraf jaye, toh turant adult baatein band kar de.
"""

user_chats = defaultdict(list)
verified = set()  # chat_ids that confirmed 18+ (restart pe reset hota hai)


def new_chat(chat_id):
    user_chats[chat_id] = [{"role": "system", "content": system_prompt}]


@bot.message_handler(commands=["start", "reset"])
def start(message):
    chat_id = message.chat.id
    if chat_id not in verified:
        bot.reply_to(
            message,
            "Ye bot sirf 18+ ke liye hai. Agar tu 18 ya usse bada hai toh 'yes' likh.",
        )
    else:
        new_chat(chat_id)
        bot.reply_to(message, "Heyy 😏 Bata aaj kya mood hai tera?")


@bot.message_handler(func=lambda m: True, content_types=["text"])
def handle_message(message):
    chat_id = message.chat.id
    text = message.text.strip()

    # 18+ check
    if chat_id not in verified:
        if text.lower() in ("yes", "haan", "ha", "i am 18+"):
            verified.add(chat_id)
            new_chat(chat_id)
            bot.reply_to(message, "Done 😏 Chal ab bata, kya chal raha hai?")
        else:
            bot.reply_to(message, "Pehle 18+ confirm karna padega. 'yes' likh.")
        return

    if not user_chats[chat_id]:
        new_chat(chat_id)

    user_chats[chat_id].append({"role": "user", "content": text})

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=user_chats[chat_id],
            temperature=0.9,
            max_tokens=1000,
        )
        reply = (response.choices[0].message.content or "").strip()
        if not reply:
            reply = "Hmm, phir se bol na 😘"

        user_chats[chat_id].append({"role": "assistant", "content": reply})

        # History control mein rakho
        if len(user_chats[chat_id]) > 18:
            user_chats[chat_id] = [user_chats[chat_id][0]] + user_chats[chat_id][-12:]

        bot.reply_to(message, reply)

    except Exception as e:
        print("Full Error →", repr(e))
        print("Body →", getattr(e, "body", None))
        bot.reply_to(message, "Arey thoda glitch aa gaya... thodi der baad try kar na 😘")


print("Bot start ho gaya hai...")
bot.infinity_polling()