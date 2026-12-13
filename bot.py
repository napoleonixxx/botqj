import telebot
from datetime import datetime
from config import TOKEN
bot = telebot.TeleBot(TOKEN)

def save_banned_user(user, reason):
    with open("banned_users.txt", "a", encoding="utf-8") as file:
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        info = f"[{time_now}] ID: {user.id} | Имя: {user.first_name} | Username: @{user.username} | Причина: {reason}\n"
        file.write(info)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я бот-модератор.")


@bot.message_handler(commands=['ban'])
def manual_ban(message):
    if message.chat.type not in ['group', 'supergroup']:
        bot.reply_to(message, "Эта команда работает только в группах.")
        return

    if not message.reply_to_message:
        bot.reply_to(message, "Чтобы забанить пользователя, ответь командой /ban на его сообщение.")
        return

    chat_id = message.chat.id
    admin_status = bot.get_chat_member(chat_id, message.from_user.id).status
    target_user = message.reply_to_message.from_user
    target_status = bot.get_chat_member(chat_id, target_user.id).status

    if admin_status not in ['administrator', 'creator']:
        bot.reply_to(message, "Только администраторы могут использовать эту команду.")
    elif target_status in ['administrator', 'creator']:
        bot.reply_to(message, "Нельзя забанить администратора!")
    else:
        save_banned_user(target_user, "Ручной бан администратором")
        bot.ban_chat_member(chat_id, target_user.id)
        bot.send_message(chat_id, f"Пользователь {target_user.first_name} забанен администратором.")


@bot.message_handler(content_types=['voice'])
def ban_for_voice(message):
    if message.chat.type in ['group', 'supergroup']:
        chat_id = message.chat.id
        user = message.from_user
        user_status = bot.get_chat_member(chat_id, user.id).status

        if user_status not in ['administrator', 'creator']:
            save_banned_user(user, "Отправка голосового сообщения")
            bot.ban_chat_member(chat_id, user.id)
            bot.delete_message(chat_id, message.message_id)
            bot.send_message(chat_id, f"Пользователь {user.first_name} забанен за голосовое сообщение!")


@bot.message_handler(content_types=['new_chat_members'])
def make_some(message):
    bot.send_message(message.chat.id, 'I accepted a new user!')
    bot.approve_chat_join_request(message.chat.id, message.from_user.id)


@bot.message_handler(func=lambda message: True)
def check_links(message):
    if message.chat.type in ['group', 'supergroup'] and message.text:
        if "https://" in message.text or "http://" in message.text:
            chat_id = message.chat.id
            user = message.from_user
            user_status = bot.get_chat_member(chat_id, user.id).status

            if user_status in ['administrator', 'creator']:
                bot.reply_to(message, "Администраторам ссылки разрешены.")
            else:
                save_banned_user(user, f"Отправка ссылки ({message.text})")
                bot.ban_chat_member(chat_id, user.id)
                bot.delete_message(chat_id, message.message_id)
                bot.send_message(chat_id, f"Пользователь {user.first_name} забанен за рекламу/ссылку!")
if __name__ == '__main__':
    print("Бот успешно запущен...")
    bot.infinity_polling()
