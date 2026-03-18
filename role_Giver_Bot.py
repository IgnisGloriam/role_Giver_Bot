from config_reader import config
import json
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.utils.markdown import text
from aiogram.utils.formatting import as_list, as_marked_section
from aiogram.types import BotCommand, BotCommandScopeDefault, BotCommandScopeAllPrivateChats, BotCommandScopeAllGroupChats

# Новая библиотека
from aiogram.types import ChatPermissions


import sql

from aiogram import F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


from aiogram.types import BotCommand

from aiogram.types.pre_checkout_query import PreCheckoutQuery
from aiogram.types.labeled_price import LabeledPrice


from yookassa import Configuration, Payment
import uuid

import datetime


def format_utc_iso(time_obj: datetime) -> str:
    """Форматирование времени в ISO 8601 с Z-суффиксом и миллисекундами"""
    return time_obj.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + 'Z'



async def setup_bot_commands():
    private_commands = [
        BotCommand(command="/start", description="Оплата"),
        BotCommand(command="/info", description="Информация о подписке"),
        BotCommand(command="/rules", description="Правила отправки объявления")
    ]
    await bot.set_my_commands(
        commands=private_commands,
        scope=BotCommandScopeAllPrivateChats()
    )

    group_commands = [
        BotCommand(command="/buy", description="Оплатить доступ к чату")
    ]
    await bot.set_my_commands(
        commands=group_commands,
        scope=BotCommandScopeAllGroupChats()
    )

# Configure logging
logging.basicConfig(level=logging.INFO)

# Initialize bot and dispatcher
bot = Bot(token=config.bot_token.get_secret_value())
dp = Dispatcher()


Configuration.account_id = config.account_id.get_secret_value()
Configuration.secret_key = config.secret_key.get_secret_value()



# Обновление
@dp.chat_member()
async def on_user_join(chat_member: types.ChatMemberUpdated):
    if chat_member.new_chat_member.status == "member":
        user_id = chat_member.from_user.id
        
        try:
            await bot.restrict_chat_member(
                chat_id=chat_member.chat.id,
                user_id=user_id,
                permissions=ChatPermissions(can_send_messages=False)
            )
        except Exception as e:
            logging.error(f"Ошибка при ограничении пользователя {user_id}: {e}")



@dp.message(Command("add_admin"))
async def add_admin(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                user_id = str(message.text)[11::]
                await sql.add_admin(user_id, added_by=message.from_user.id)
                await message.answer("Готова - добавил")
            except:
                await message.answer("Сломалось")

@dp.message(Command("delete_admin"))
async def delete_admin(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                user_id = str(message.text)[14::]
                await sql.remove_admin(user_id)
                await message.answer("Готова - удалил")
            except:
                await message.answer("Сломалось")

@dp.message(Command("delete_user"))
async def delete_user(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                user_id = str(message.text)[13::]
                await sql.remove_user(user_id)
                await message.answer("Готова - удалил")
            except:
                await message.answer("Сломалось")

@dp.message(Command("show_admins"))
async def show_admins(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                result = sql.list_admins_handler()
                await message.answer(result)
            except:
                await message.answer("Сломалось")


@dp.message(Command("show_users"))
async def show_admins(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                result = sql.list_users_handler()
                await message.answer(result)
            except:
                await message.answer("Сломалось")


@dp.message(Command("get_link"))
async def get_link(message: Message):
    if message.chat.type == 'private':
        if (message.from_user.id == 2055478225 or message.from_user.id == 1223643418):
            try:
                user_id = str(message.text)[10::]
                user = await bot.get_chat(user_id)
                await message.answer(f"t.me/{user.username}")
            except:
                await message.answer("Сломалось")


@dp.message(Command("buy"))
async def process_chat_message(message: Message):
    def get_bot_keyboard() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Нажмите", url=config.bot_url)] # снизу
        ])
    await message.reply("Перейдите для предоставления доступа к чату", reply_markup=get_bot_keyboard())


@dp.message(Command("info"))
async def show_info(message: Message):
    if message.chat.type == 'private':
        try:
            result = sql.get_user_data(message.from_user.id)
            await message.answer(result)
        except:
            await message.answer("Вы не оплатили доступ к чату. Чтобы отправлять сообщения, оплатите доступ, используя команду '/start'")
    else:
        await message.delete()


@dp.message(Command("start"))
async def process_chat_message(message: Message):
    if message.chat.type == 'private':
        await message.answer("Хотите оплатить?", reply_markup=get_purchase_keyboard())
    else:
        await message.delete()
        


@dp.message(Command("rules"))
async def show_rules(message: Message):
    if message.chat.type == 'private':
        await message.answer("АДМИНИСТРАЦИЯ ГРУППЫ ОКАЗЫВАЕТ ИНФОРМАЦИОННЫЕ УСЛУГИ И ПРЕДОСТАВЛЯЕТ ПЛОЩАДКУ ДЛЯ ТОГО, ЧТОБЫ МОГЛИ ВСТРЕТИТЬСЯ РАБОТОДАТЕЛЬ И РАБОТНИК!!!"
                             "\n"
                             "\nАДМИНИСТРАЦИЯ ГРУППЫ НЕ НЕСЁТ ОТВЕТСТВЕННОСТИ ЗА СДЕЛКИ МЕЖДУ ЗАКАЗЧИКОМ И РАБОТНИКОМ!!!"
                             "\n"
                             "\nАДМИНИСТРАЦИЯ ГРУППЫ НЕ НЕСЕТ ОТВЕТСТВЕННОСТИ ЗА КАЧЕСТВО КАКИХ ЛИБО ВЫПОЛНЕННЫХ РАБОТ И ДОГОВОРЕННОСТЕЙ МЕЖДУ ЗАКАЗЧИКОМ И РАБОТНИКОМ!!!"
                             "\n"
                             "\nКАК ПРАВИЛЬНО РАЗМЕСТИТЬ ОБЪЯВЛЕНИЕ В ЧАТЕ"
                             "\n1. Сколько нужно человек"
                             "\n2. Какие работы нужно выполнить"
                             "\n3. Время заказа"
                             "\n4. Где находится объект"
                             "\n5. Стоимость работы"
                             "\n6. Фото объекта(если есть)"
                             "\nВНИМАНИЕ - Объявления, составленные неправильно, будут удалятся администрацией."
                             "\n"
                             "\n|                       ВАЖНО                       |"
                             "\nПРИ РАЗМЕЩЕНИЕ ПОСТА ИЛИ ОБЪЯВЛЕНИЯ, ПРОПИСЫВАЙТЕ ЧТО ИМЕННО НУЖНО ДЕЛАТЬ И КАКИЕ РАБОТЫ ВЫПОЛНЯТЬ."
                             "\n"
                             "\n7. После назначения людей на заявку, Диспетчер закрывает заказ в общем чате. Закрывает за кем считает нужным."
                             "\n"
                             "\n8. ВНИМАНИЕ - за следующие нарушения последует штраф или же удаление из чата"
                             "\n   1) Невыход на заказ БАН во всех группах по работе."
                             "\n   2) Пришел на заявку в неадекватном состоянии"
                             "\n   3) Не скинул комиссию"
                             "\n"
                             "\n9. 🤫Цену за которую вы работаете не разглашать заказчику, водителю, представителям и другим лицам!🤫 Цену клиентам не накручивать; при появлении дополнительных работ не указанных в заявке, сразу звонить/писать диспетчеру!"
                             "\n"
                             "\n10. Получение денег идет через Оператора кто даёт вам заказ в беседе."
                             "\n"
                             "\n11. Оплата не менее 300р за час работы. Минимальная оплата за 2 часа. В редких исключениях(короткие заказы) от 500р за заказ."
                             "\n"
                             "\n12. Смены продолжительностью от 8ч, от 2400р.")
    else:
        await message.delete()




PRICES = {"1message": 20, "day": 100, "week": 500, "month": 1000}

# это не трогай
MAX_MASSAGES = 5
ACTIVE_USERS = {}
IS_DELITING_ACTIVE_USERS = {}


async def active_users_cleaner():
    await asyncio.sleep(60*60*24) #сутки
    ACTIVE_USERS.clear()






def get_purchase_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"1 сообщение - {PRICES["1message"]} рублей", callback_data="1message")],
        [InlineKeyboardButton(text=f"День - {PRICES["day"]} рублей", callback_data="day")],
        [InlineKeyboardButton(text=f"Неделя - {PRICES["week"]} рублей", callback_data="week")],
        [InlineKeyboardButton(text=f"Месяц - {PRICES["month"]} рублей", callback_data="month")]
    ])

def get_bot_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Нажмите", url=config.bot_url)] # снизу
    ])
    




def create(amount: int, button: str, user_id: int):    
    try:    
        id_key = str(uuid.uuid4())
        expires_at = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15, days=1)).isoformat()[:-9] + 'Z'
        payment = Payment.create({
            "amount": {
                "value": str(amount) + ".00",
                "currency": "RUB"
            },
            "confirmation": {
                "type": "redirect",
                "return_url": "https://t.me/role_Giver_Bot"
            },
            "metadata": {
                "user_id": user_id,
                "tariff": button
            },
            "capture": True,
            "description": f"{button} за {amount}р",
            "expires_at": expires_at,
            "test": False,
            "receipt": {  
                "customer": {
                    "email": "kassaoplaty@yandex.ru"
                },
                "items": [
                    {
                        "description": button,
                        "quantity": "1",
                        "amount": {
                            "value": str(PRICES[button]),
                            "currency": "RUB"
                        },
                        "vat_code": 1  
                    }
                ]
            }
        }, id_key)
        logging.info(payment.created_at)
        #payment.expires_at = expires_at
        logging.info(payment.expires_at)
        logging.info(expires_at)
        return payment.confirmation.confirmation_url, payment.id 
    except Exception as e:
        logging.info(e)

@dp.callback_query()
async def process_callback_query(callback_query: types.CallbackQuery, bot: Bot) -> None:
    try:
        ACTIVE_USERS[callback_query.from_user.id] = ACTIVE_USERS.get(callback_query.from_user.id, 0) + 1
        if ACTIVE_USERS[callback_query.from_user.id] <= MAX_MASSAGES:
            button = callback_query.data    
            payment_url, payment_id = create(PRICES[button], button, callback_query.from_user.id)

            def get_invoice_keyboard() -> InlineKeyboardMarkup:
                return InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text= f"Оплатить {PRICES[button]} рублей", url= payment_url)]
                ])
            
            await bot.send_message(chat_id=callback_query.from_user.id, text="После оплаты, пожалуйста, дождитесь сообщения об успешной оплате", reply_markup=get_invoice_keyboard())
            
            task1 = asyncio.create_task(monitor_payment(payment_id, callback_query.from_user.id, button))
            task2 = asyncio.create_task(task_clear_waitlist(callback_query.from_user.id))


        else:
            if ACTIVE_USERS[callback_query.from_user.id] == MAX_MASSAGES+1:
                await bot.send_message(callback_query.from_user.id, "От вас слишком часто поступали запросы, пожалуйста, подождите")
                await task_clear_waitlist(callback_query.from_user.id)
                
            
    except Exception as e:
        logging.error(f"Ошибка при выполнении покупки: {e}")
        await bot.send_message(chat_id=callback_query.from_user.id, text="Произошла ошибка при обработке команды!")


async def task_clear_waitlist(user_id: int):
    if IS_DELITING_ACTIVE_USERS.get(user_id, 0) == 0:
        IS_DELITING_ACTIVE_USERS[user_id] = 1
        await clear_waitlist(user_id)

async def clear_waitlist(user_id: int) -> None:
    await asyncio.sleep(5*60) # 5 минут
    if user_id in ACTIVE_USERS:
        del ACTIVE_USERS[user_id]
    if user_id in IS_DELITING_ACTIVE_USERS:
        del IS_DELITING_ACTIVE_USERS[user_id]

async def monitor_payment(payment_id: str, chat_id: int, button: str) -> None:
    retry_interval = 30
    max_retries = 2*60 + 2*15 # 2*60 = 1 час, плюс ещё 15 минут
    retries = 0

    while retries < max_retries:
        payment = json.loads(Payment.find_one(payment_id).json())
        logging.info(f"Checking payment status for: {payment['description']}")

        #logging.info(f"Del1: {payment['created_at']}")
        logging.info(f"Del2: {payment}")
        
        logging.info(f"ACTIVE_USERS = {len(ACTIVE_USERS)}, IS_DELITING_ACTIVE_USERS = {len(IS_DELITING_ACTIVE_USERS)}")

        if payment['status'] == 'succeeded':
            await handle_successful_payment(payment, chat_id, button)
            return

        await asyncio.sleep(retry_interval)
        retries += 1


async def handle_successful_payment(payment, chat_id: str, button):
    match button:
        case "week":
            await sql.add_to_db(chat_id, days=7, count_messages=0)
        case "month":
            await sql.add_to_db(chat_id, days=30, count_messages=0)
        case "1message":
            await sql.add_to_db(chat_id, days=0, count_messages=1)
        case "day":
            await sql.add_to_db(chat_id, days=1, count_messages=0)
        case _:
            await bot.send_message(chat_id, "Ошибка!")
    await bot.send_message(chat_id, "Оплата проведена успешно! Теперь вы можете отправлять сообщения в группу")
    
    logging.info(f"Получен платеж от {chat_id}")



@dp.message()
async def process_chat_message(message: Message):
    if message.chat.type == 'private':
        await message.answer("Хотите оплатить?", reply_markup=get_purchase_keyboard())
    else:
        #hotfix
        try:
            chat_member = await bot.get_chat_member(
                chat_id=message.chat.id,
                user_id=message.from_user.id
            )
            if chat_member.status in ['creator', 'administrator']:
                return  # Не удалять сообщения админов чата
        except Exception as e:
            logging.error(f"Chat member check error: {e}")

        try:
            user_id = str(message.from_user.id)
            user = await bot.get_chat(user_id)
            if "t.me/{user.username}" == "t.me/Gruzchiki70GazeliYaroslavl":
                return
        except:
            await message.answer("Сломалось")


        if (message.date.timestamp()) < (datetime.datetime.now().timestamp() - 60*20): #60 - одна минута
            return
        
        if message.reply_to_message:
            if message.reply_to_message.from_user.id == message.from_user.id:
                logging.info("reply and user - same id")
                return
                
        if (sql.has_active_subscription(message.from_user.id) or sql.is_admin(message.from_user.id)):
            await sql.decrease_user_count(message.from_user.id)
        else:
            try:
                await bot.send_message(message.from_user.id, "Здравствуйте! Для отправки сообщений необходимо оплатить доступ к чату группы. Напишите мне команду '/start' для проведения оплаты."
                                                            "\nОБЯЗАТЕЛЬНО ПРОЧТИТЕ ПРАВИЛА РАЗМЕЩЕНИЯ ОБЪЯВЛЕНИЙ!!!"
                                                            "\nОбъявления, составленные неправильно, будут удалятся администрацией. Чтобы прочесть правила напишите мне команду '/rules'.")
                await message.delete()
            except:
                sent = await message.reply("Перейдите для предоставления доступа к чату", reply_markup=get_bot_keyboard()) # сверху

                await delete_with_delay(message = message, delay=3) # не ставь тут задержку большую, ведь!!!!:
                await delete_with_delay(message = sent, delay=5*60) # эта команды выполнится ПОСЛЕ ЗАВЕРШЕНИЯ команды выше


async def delete_with_delay(message: Message, delay: int = 10):
    await asyncio.sleep(delay)
    try:
        await message.delete()
    except Exception as e:
        print(f"Ошибка удаления: {e}")
    



async def main():
    await bot.delete_webhook(drop_pending_updates=False)
    await setup_bot_commands()
    await dp.start_polling(bot)
    await active_users_cleaner()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
