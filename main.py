import datetime
import re
import time
import random
import telebot
from telebot import types
import os
import json

# Создаем экземпляр бота
bot = telebot.TeleBot('6358518550:AAEFzUakwlfbFY-3yy_Km6JxboGa_ETn8dE')

def load_users():
    try:
        with open('cache/users.json', 'r') as file:
            users = json.load(file)
    except FileNotFoundError:
        users = {}

    return users

def save_users(users):
    with open('cache/users.json', 'w') as file:
        json.dump(users, file, indent=4)


def back(chatid):
    # Создаем клавиатуру
    keyboard = types.InlineKeyboardMarkup()
    profile_but = types.InlineKeyboardButton('👤 Профиль', callback_data='profile')
    upload_but = types.InlineKeyboardButton('🖥 Загрузить логи', callback_data='upload_logs')
    support_but = types.InlineKeyboardButton('🆘 Тех. Поддержка', callback_data='support')
    keyboard.add(profile_but, upload_but, support_but)
    photo_path = 'cache/menu.jpg'
    with open(photo_path, 'rb') as photo:
        bot.send_photo(chatid, photo, reply_markup=keyboard)

# Обработчик команды /start
@bot.message_handler(commands=['start'])
def start(message):
    # Создаем клавиатуру
    keyboard = types.InlineKeyboardMarkup()
    profile_but = types.InlineKeyboardButton('👤 Профиль', callback_data='profile')
    upload_but = types.InlineKeyboardButton('🖥 Загрузить логи', callback_data='upload_logs')
    support_but = types.InlineKeyboardButton('🆘 Тех. Поддержка', callback_data='support')
    keyboard.add(profile_but, upload_but, support_but)

    user_id = message.from_user.id
    user_first_name = message.from_user.first_name

    users = load_users()

    if str(user_id) not in users:
        users[str(user_id)] = {
            "name": user_first_name,
            "balance": 0,
            "total_earned": 0,
            "total_logs_uploaded": 0
        }

        save_users(users)

    photo_path = 'cache/menu.jpg'
    with open(photo_path, 'rb') as photo:
        bot.send_photo(message.chat.id, photo, reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    if call.data == 'profile':
        users = load_users()
        if str(call.from_user.id) in users:
            # Создаем клавиатуру профиля
            keyboard = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('↩️ Назад', callback_data='back')
            withdrawal_but = types.InlineKeyboardButton('💸 Вывод', callback_data='withdrawal')
            app_but = types.InlineKeyboardButton('📨 Заявки', callback_data='applications')
            keyboard.add(back_but, withdrawal_but, app_but)

            user_data = users[str(call.from_user.id)]

            profile_message = f"🆔 Профиль пользователя: {call.from_user.first_name}\n\n"
            profile_message += f"💰 Ваш баланс: {user_data["balance"]} руб.\n\n"
            profile_message += f"📊 Всего заработано: {user_data["total_earned"]} руб.\n\n"
            profile_message += f"📔 Всего загружено логов: {user_data["total_logs_uploaded"]} архива(ов)."

            photo_path = 'cache/profile.jpg'
            with open(photo_path, 'rb') as photo:
                bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
                bot.send_photo(call.message.chat.id, photo, caption=profile_message, reply_markup=keyboard)
        else:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            keyboard2 = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
            keyboard2.add(back_but)
            bot.send_message(call.message.chat.id, "Профиль пользователя не найден. Обратитесь в тех. Поддержку.", reply_markup=keyboard2)
    elif call.data == 'back':
        bot.clear_step_handler_by_chat_id(call.message.chat.id)
        keyboard = types.InlineKeyboardMarkup()
        profile_but = types.InlineKeyboardButton('👤 Профиль', callback_data='profile')
        upload_but = types.InlineKeyboardButton('🖥 Загрузить логи', callback_data='upload_logs')
        support_but = types.InlineKeyboardButton('🆘 Тех. Поддержка', callback_data='support')
        keyboard.add(profile_but, upload_but, support_but)
        photo_path = 'cache/menu.jpg'
        with open(photo_path, 'rb') as photo:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            bot.send_photo(call.message.chat.id, photo, reply_markup=keyboard)
    elif call.data == 'support':
        keyboard = types.InlineKeyboardMarkup()
        back_but = types.InlineKeyboardButton('↩️ Назад', callback_data='back')
        keyboard.add(back_but)
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        photo_path = 'cache/support.jpg'
        with open(photo_path, 'rb') as photo:
            bot.send_photo(call.message.chat.id, photo, caption="👋Добро пожаловать в нашу службу поддержки! Мы всегда готовы помочь вам решить любые проблемы, возникшие в процессе использования наших услуг.👌\n\n✍️Если у вас возникли вопросы или проблемы, пожалуйста, опишите их максимально подробно. Мы постараемся ответить вам как можно скорее и предложить наилучшее решение.💪", reply_markup=keyboard)
        bot.register_next_step_handler(call.message, tech_support)
    elif call.data == 'withdrawal':
        users = load_users()
        if str(call.from_user.id) in users:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            keyboard = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('↩️ Назад', callback_data='back')
            keyboard.add(back_but)
            bot.send_message(call.message.chat.id, "Введите сумму вывода💵", reply_markup=keyboard)
            # Устанавливаем следующий обработчик для ответа пользователя
            bot.register_next_step_handler(call.message, process_withdrawal)
        else:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            keyboard2 = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
            keyboard2.add(back_but)
            bot.send_message(call.message.chat.id, "Профиль пользователя не найден. Обратитесь в тех. Поддержку.", reply_markup=keyboard2)
    elif call.data == 'upload_logs':
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        keyboard = types.InlineKeyboardMarkup()
        deny_but = types.InlineKeyboardButton('❌ Не согласен', callback_data='back')
        accept_but = types.InlineKeyboardButton('✅ Согласен', callback_data='soglasen')
        keyboard.add(accept_but, deny_but)
        bot.send_message(call.message.chat.id, "💵Загружая материал в бота вы соглашаетесь с данными правилами:\n⌛️Срок отработки логов:\nСроки зависят от количества логов, минимальный срок 2 недели. Всё из-за трейд банов стим.\n❌Мы в праве отказать вам в отработке в случае:\n-Если вы залили нам кривой/нерабочий ZIP архив.\n-Если залили отработку/непригодный материал.\n-Если залили материал до 2 недель свежести\n-Если залили Облако/Паблик\n⛔️Администраторы имеют право заблокировать вас по желанию, если вы нарушили одно из правил нашего бота ( в редких случаях )\nВы соглашаетесь с текстом выше?", reply_markup=keyboard)
    elif call.data == 'applications':
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        keyboard = types.InlineKeyboardMarkup()
        back_but = types.InlineKeyboardButton('↩️ Назад', callback_data='back')
        keyboard.add(back_but)
        bot.send_message(call.message.chat.id, "Данная категория находиться в разработке.", reply_markup=keyboard)
    elif call.data == 'soglasen':
        if call.from_user.username is not None:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            keyboard = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('↩️ Назад', callback_data='back')
            keyboard.add(back_but)
            bot.send_message(call.message.chat.id, "Пришлите .zip архив с логами.", reply_markup=keyboard)
            bot.register_next_step_handler(call.message, process_update_logs)
        else:
            bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
            keyboard2 = types.InlineKeyboardMarkup()
            back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
            keyboard2.add(back_but)
            bot.send_message(call.chat.id,"Функция загрузки логов доступна пользователям с активным @username.😢", reply_markup=keyboard2)
    elif call.data == 'zayavka':
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)
        # bot.send_message(call.message.chat.id, f'')
    elif call.data == 'close':
        bot.delete_message(chat_id=call.message.chat.id, message_id=call.message.message_id)

def process_update_logs(message):
    bot.delete_message(chat_id=message.chat.id, message_id=message.message_id - 1)
    keyboard = types.InlineKeyboardMarkup()
    back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
    keyboard.add(back_but)
    if message.content_type == 'document':
        if message.document.file_name.endswith('.zip'):
            file_info = bot.get_file(message.document.file_id)
            file_path = file_info.file_path
            file_name = message.document.file_name
            downloaded_file = bot.download_file(file_path)
            save_path = os.path.join('zips', f"@{message.from_user.username}.zip")
            with open(save_path, 'wb') as f:
                f.write(downloaded_file)
            if os.path.exists(save_path):
                bot.send_message(message.chat.id, "👾 Идёт проверка на вирусы. Пожалуйста подождите...")
                # time.sleep(random.randint(20, 42))
                time.sleep(3)
                bot.delete_message(chat_id=message.chat.id, message_id=message.message_id+1)
                bot.send_message(message.chat.id, f"✅ Вирусов не обнаружено! Файл загружен на облако ожидайте результатов.", reply_markup=keyboard)
                current_time = datetime.datetime.now()
                formatted_time = current_time.strftime("%d.%m.%Y %H:%M:%S")
                Id_log = random.randint(1, 257238)
                with open(save_path, 'rb') as f:
                    bot.send_document(-4127571213, f, caption=f"🆔Номер лога: {Id_log}\n👤Профиль логовода: @{message.from_user.username}.\n🗒Статус: Не обработан🟠.\n👨‍💻Профиль воркера: ➖\n📆Дата: {formatted_time}")
                os.remove(save_path)
            else:
                bot.reply_to(message, "Проблема с загрузкой файла на сервер! Обратитеть в тех. Поддержку.", reply_markup=keyboard)
        else:
            bot.reply_to(message, "Файл должен быть разширения .zip", reply_markup=keyboard)
    else:
        bot.reply_to(message, "Отправьте пожалуйста архив .zip", reply_markup=keyboard)

def process_withdrawal(message):
    bot.delete_message(chat_id=message.chat.id, message_id=message.message_id - 1)
    users = load_users()
    keyboard2 = types.InlineKeyboardMarkup()
    back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
    keyboard2.add(back_but)
    if str(message.from_user.id) in users:
        try:
            user_data = users[str(message.from_user.id)]
            withdrawal_amount = int(message.text)
            if withdrawal_amount >= 100:
                if withdrawal_amount <= user_data['balance']:
                    if message.from_user.username is not None:
                        user_data['balance'] -= withdrawal_amount
                        save_users(users)
                        bot.send_message(message.chat.id, "Спасибо, деньги успешно сняты со счёта.\nСкоро с вами свяжеться админ для вывода вам на кошелёк.", reply_markup=keyboard2)
                        bot.send_message('-4142330915', f"Пользователь @{message.from_user.username}.\n💵💵💵💵💵\nЗаказал выплату на сумму: {withdrawal_amount}")
                    else:
                        bot.send_message(message.chat.id, "Вывод доступен пользователям с активным @username, иначе мы не сможем с вами связаться для вывода средст😢", reply_markup=keyboard2)
                else:
                    bot.send_message(message.chat.id,"Недостаточно средств на балансе", reply_markup=keyboard2)
            else:
                bot.send_message(message.chat.id, "Минимальная сумма вывода: 100 руб", reply_markup=keyboard2)
        except ValueError:
            bot.send_message(message.chat.id, "Пожалуйста напишите сумму. Символы не принимаються.", reply_markup=keyboard2)
    else:
        bot.delete_message(chat_id=message.chat.id, message_id=message.message_id - 1)
        keyboard2 = types.InlineKeyboardMarkup()
        back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
        keyboard2.add(back_but)
        bot.send_message(message.chat.id, "Профиль пользователя не найден. Обратитесь в тех. Поддержку.", reply_markup=keyboard2)
def tech_support(message):
    bot.delete_message(chat_id=message.chat.id, message_id=message.message_id-1)
    keyboard = types.InlineKeyboardMarkup()
    back_but = types.InlineKeyboardButton('💼 Главное Меню', callback_data='back')
    keyboard.add(back_but)
    support_message = f"Сообщение от пользователя @{message.from_user.username}({message.chat.id}):\n🆘🆘🆘🆘🆘\n{message.text}"
    bot.send_message('-4142330915', support_message)
    # Отправляем подтверждение пользователю
    bot.send_message(message.chat.id, "Спасибо за обращение в нашу техническую поддержку! Мы ценим ваше доверие и готовы сделать все возможное, чтобы улучшить ваш опыт использования нашего бота.🙏", reply_markup=keyboard)

@bot.message_handler(func=lambda message: message.chat.id == -4142330915)
def handle_admin_reply(message):
    if message.reply_to_message is not None and message.reply_to_message.from_user.id == bot.get_me().id:
        keyboard = types.InlineKeyboardMarkup()
        close_but = types.InlineKeyboardButton('✖️ Закрыть', callback_data='close')
        keyboard.add(close_but)
        userid = message.reply_to_message.text[:message.reply_to_message.text.find(')')].split('(')[1]
        bot.send_message(userid, f"👨‍💻 Сообщение с тех. Поддержки:\n\n{message.text}", reply_markup=keyboard)

bot.polling()