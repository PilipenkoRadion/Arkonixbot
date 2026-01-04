from aiogram import F, Router
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

import aiosqlite as sq
import app.keyboards as kb
from app.database import (
    add_support_request,
    add_bug_report,
    add_registration,
    add_job_application,
)
from config import BOT_INFO, CHAT_ID_ADMIN

router = Router()

# --- СОСТОЯНИЯ (FSM) ---


class Reg(StatesGroup):
    name = State()
    number = State()


class Support(StatesGroup):
    message = State()


class TechSupport(StatesGroup):
    message = State()


class Recruitment(StatesGroup):
    name = State()
    age = State()
    skills = State()
    experience = State()
    portfolio = State()
    motivation = State()


# --- ОСНОВНЫЕ КОМАНДЫ ---


@router.message(CommandStart())
async def cmd_start(message: Message):
    user_name = message.from_user.first_name
    await message.answer(
        f"👋 <b>Привет, {user_name}!</b>\n\n"
        f"🤖 Добро пожаловать в <b>ARKONIX Support Bot</b>\n\n"
        f"🆔 Ваш ID: <code>{message.from_user.id}</code>\n\n"
        f"📋 Используйте /reg для регистрации\n"
        f"💬 или выберите действие из меню ниже:",
        reply_markup=kb.main,
        parse_mode="HTML",
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "🆘 <b>Нужна помощь?</b>\n\n"
        "📞 Служба поддержки: <a href='https://t.me/DraveFafner'>@DraveFafner</a>\n"
        "💬 Используйте кнопки меню для навигации\n\n"
        "Мы ответим в течение 24 часов!",
        parse_mode="HTML",
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message):
    await message.answer(
        "📋 <b>Главное меню ARKONIX</b>\n\nВыберите нужное действие из меню ниже:",
        reply_markup=kb.main,
        parse_mode="HTML",
    )


@router.message(Command("cancel"))
async def cancel_handler(message: Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("Нечего отменять.")
        return

    await state.clear()
    await message.answer("Действие отменено.", reply_markup=kb.main)


# --- ЛОГИКА КНОПОК МЕНЮ ---


@router.message(F.text == "📖 Узнать больше")
async def about_info(message: Message):
    await message.answer(BOT_INFO, parse_mode="HTML")


# --- РЕКРУТИНГ (👥 Стать частью команды) ---


@router.message(F.text == "👥 Стать частью команды")
async def join_team_start(message: Message, state: FSMContext):
    await state.set_state(Recruitment.name)
    await message.answer(
        "🚀 <b>Карьера в ARKONIX</b>\n\n"
        "Мы ищем талантливых специалистов!\n\n"
        "💼 <b>Открытые позиции:</b>\n"
        "• Backend / Frontend разработчики\n"
        "• Designers\n"
        "• AI специалисты\n"
        "• Security эксперты\n"
        "• Marketing менеджеры\n\n"
        "📋 Давайте начнём заполнение анкеты!\n\n"
        "👤 <b>Шаг 1/6:</b> Как вас зовут?",
        parse_mode="HTML",
    )


@router.message(Recruitment.name)
async def recruitment_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Recruitment.age)
    await message.answer(
        f"✅ Приятно познакомиться, <b>{message.text}</b>!\n\n"
        f"🎂 <b>Шаг 2/6:</b> Сколько вам лет?",
        parse_mode="HTML",
    )


@router.message(Recruitment.age)
async def recruitment_age(message: Message, state: FSMContext):
    await state.update_data(age=message.text)
    await state.set_state(Recruitment.skills)
    await message.answer(
        "💡 <b>Шаг 3/6:</b> Какие у вас навыки?\n\n"
        "<i>Например: Python, JavaScript, UI/UX Design, Marketing</i>",
        parse_mode="HTML",
    )


@router.message(Recruitment.skills)
async def recruitment_skills(message: Message, state: FSMContext):
    await state.update_data(skills=message.text)
    await state.set_state(Recruitment.experience)
    await message.answer(
        "📊 <b>Шаг 4/6:</b> Опишите ваш опыт работы\n\n"
        "<i>Например: 3 года Backend разработки, работал в компании X</i>",
        parse_mode="HTML",
    )


@router.message(Recruitment.experience)
async def recruitment_experience(message: Message, state: FSMContext):
    await state.update_data(experience=message.text)
    await state.set_state(Recruitment.portfolio)
    await message.answer(
        "🎨 <b>Шаг 5/6:</b> Есть ли у вас портфолио или GitHub?\n\n"
        '<i>Отправьте ссылку или напишите "Нет"</i>',
        parse_mode="HTML",
    )


@router.message(Recruitment.portfolio)
async def recruitment_portfolio(message: Message, state: FSMContext):
    await state.update_data(portfolio=message.text)
    await state.set_state(Recruitment.motivation)
    await message.answer(
        "💬 <b>Шаг 6/6:</b> Почему вы хотите работать в ARKONIX?\n\n"
        "<i>Расскажите о своей мотивации</i>",
        parse_mode="HTML",
    )


@router.message(Recruitment.motivation)
async def recruitment_done(message: Message, state: FSMContext):
    await state.update_data(motivation=message.text)
    data = await state.get_data()

    # Получаем данные пользователя
    user_id = message.from_user.id
    username = (
        f"@{message.from_user.username}" if message.from_user.username else "Нет ника"
    )

    # Сохраняем в базу данных
    await add_job_application(
        user_id,
        data["name"],
        data["age"],
        data["skills"],
        data["experience"],
        data["portfolio"],
        data["motivation"],
        username,
    )

    # Отправляем админу красивую анкету
    await message.bot.send_message(
        CHAT_ID_ADMIN,
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"    💼 <b>НОВАЯ АНКЕТА</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"👤 <b>Имя:</b> {data['name']}\n"
        f"🎂 <b>Возраст:</b> {data['age']}\n"
        f"💬 <b>Контакт:</b> {username}\n"
        f"🆔 <b>User ID:</b> <code>{user_id}</code>\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"💡 <b>Навыки:</b>\n{data['skills']}\n\n"
        f"📊 <b>Опыт работы:</b>\n{data['experience']}\n\n"
        f"🎨 <b>Портфолио:</b>\n{data['portfolio']}\n\n"
        f"💬 <b>Мотивация:</b>\n{data['motivation']}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━",
        parse_mode="HTML",
    )

    # Подтверждение пользователю
    await message.answer(
        "✅ <b>Анкета успешно отправлена!</b>\n\n"
        "🎉 Спасибо за интерес к ARKONIX!\n\n"
        "📋 <b>Ваши данные:</b>\n"
        f"👤 Имя: {data['name']}\n"
        f"🎂 Возраст: {data['age']}\n"
        f"💡 Навыки: {data['skills']}\n\n"
        "📞 Наш HR-менеджер свяжется с вами в ближайшее время!\n\n"
        "<i>Обычно мы отвечаем в течение 48 часов.</i>",
        parse_mode="HTML",
        reply_markup=kb.main,
    )

    await state.clear()


# --- ТЕХНИЧЕСКАЯ ПОДДЕРЖКА (🛠 Поддержка) ---


@router.message(F.text == "🛠 Поддержка")
async def support_info(message: Message, state: FSMContext):
    await state.set_state(TechSupport.message)
    await message.answer(
        "🛠 <b>Техническая поддержка</b>\n\n"
        "Опишите вашу проблему или вопрос.\n"
        "Свободный оператор ответит вам в течение 24 часов.\n\n"
        "💬 Напишите ваше сообщение:",
        parse_mode="HTML",
    )


@router.message(TechSupport.message)
async def forward_support_to_admin(message: Message, state: FSMContext):
    user_name = message.from_user.full_name
    user_contact = (
        f"@{message.from_user.username}" if message.from_user.username else "Нет ника"
    )

    # Сохраняем в таблицу support_requests
    await add_support_request(user_name, user_contact, message.text)

    await message.bot.send_message(
        CHAT_ID_ADMIN,
        f"🛠 <b>ТЕХПОДДЕРЖКА</b>\n"
        f"От: {user_name} ({user_contact})\n"
        f"ID: <code>{message.from_user.id}</code>\n\n"
        f"Вопрос: {message.text}",
        parse_mode="HTML",
    )

    await message.answer(
        "✅ Ваше обращение принято!\nОжидайте ответа в течение 24 часов.",
        parse_mode="HTML",
        reply_markup=kb.main,
    )
    await state.clear()


# --- СИСТЕМА ТИКЕТОВ (⚠️ Сообщить о проблеме) ---


@router.message(F.text == "⚠️ Сообщить о проблеме")
async def report_problem(message: Message, state: FSMContext):
    await state.set_state(Support.message)
    await message.answer(
        "🚨 <b>Сообщить о проблеме</b>\n\n"
        "Опишите подробно проблему или баг, который вы обнаружили.\n\n"
        "📝 <b>Что указать:</b>\n"
        "• Что произошло?\n"
        "• Когда это случилось?\n"
        "• Какие действия вы выполняли?\n\n"
        "💬 Напишите ваше сообщение:",
        parse_mode="HTML",
    )


@router.message(Support.message)
async def forward_bug_to_admin(message: Message, state: FSMContext):
    user_name = message.from_user.full_name
    user_contact = (
        f"@{message.from_user.username}" if message.from_user.username else "Нет ника"
    )

    # Сохраняем в таблицу bug_reports
    await add_bug_report(user_name, user_contact, message.text)

    await message.bot.send_message(
        CHAT_ID_ADMIN,
        f"🚨 <b>НОВЫЙ ТИКЕТ (БАГ)</b>\n"
        f"От: {user_name} ({user_contact})\n"
        f"ID: <code>{message.from_user.id}</code>\n\n"
        f"Сообщение: {message.text}",
        parse_mode="HTML",
    )

    await message.answer(
        "✅ Ваше сообщение отправлено администрации. Спасибо!", reply_markup=kb.main
    )
    await state.clear()


# --- БЛОК РЕГИСТРАЦИИ (/reg) ---


@router.message(Command("reg"))
async def reg_start(message: Message, state: FSMContext):
    await state.set_state(Reg.name)
    await message.answer(
        "📝 <b>Регистрация в ARKONIX</b>\n\n"
        "Давайте познакомимся!\n"
        "Введите ваше <b>имя</b>:",
        parse_mode="HTML",
    )


@router.message(Reg.name)
async def reg_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Reg.number)
    user_name = message.text
    await message.answer(
        f"👋 Приятно познакомиться, <b>{user_name}</b>!\n\n"
        f"Теперь укажите ваш <b>номер телефона</b>:",
        parse_mode="HTML",
    )


@router.message(Reg.number)
async def reg_done(message: Message, state: FSMContext):
    await state.update_data(number=message.text)
    data = await state.get_data()

    # Сохраняем регистрацию в базу данных
    user_id = message.from_user.id
    name = data["name"]
    phone = data["number"]
    username = (
        f"@{message.from_user.username}" if message.from_user.username else "Нет ника"
    )

    await add_registration(user_id, name, phone, username)

    # Уведомляем админа о новой регистрации
    await message.bot.send_message(
        CHAT_ID_ADMIN,
        f"📝 <b>НОВАЯ РЕГИСТРАЦИЯ</b>\n\n"
        f"👤 Имя: {name}\n"
        f"📱 Телефон: {phone}\n"
        f"🆔 User ID: <code>{user_id}</code>\n"
        f"💬 Username: {username}",
        parse_mode="HTML",
    )

    await message.answer(
        f"✅ <b>Регистрация успешно завершена!</b>\n\n"
        f"👤 Имя: {name}\n"
        f"📱 Номер: {phone}\n\n"
        f"Спасибо за регистрацию в ARKONIX!",
        parse_mode="HTML",
        reply_markup=kb.main,
    )
    await state.clear()


# --- АДМИН-ФУНКЦИИ ---


@router.message(Command("stats"))
async def get_stats(message: Message):
    if message.from_user.id != CHAT_ID_ADMIN:
        await message.answer("⛔ У вас нет прав для этой команды.")
        return

    try:
        async with sq.connect("arkonix.db") as db:
            # Считаем баги
            async with db.execute("SELECT COUNT(*) FROM bug_reports") as cursor:
                bugs = await cursor.fetchone()

            # Считаем техподдержку
            async with db.execute("SELECT COUNT(*) FROM support_requests") as cursor:
                support = await cursor.fetchone()

            # Считаем регистрации
            async with db.execute("SELECT COUNT(*) FROM registrations") as cursor:
                regs = await cursor.fetchone()

            # Считаем анкеты на работу
            async with db.execute("SELECT COUNT(*) FROM job_applications") as cursor:
                jobs = await cursor.fetchone()

            await message.answer(
                f"📊 <b>Статистика:</b>\n\n"
                f"👥 Регистраций: {regs[0]}\n"
                f"💼 Анкет на работу: {jobs[0]}\n"
                f"🚨 Багов: {bugs[0]}\n"
                f"🛠 Поддержка: {support[0]}\n"
                f"━━━━━━━━━━━━━━━\n"
                f"📋 Всего обращений: {bugs[0] + support[0]}",
                parse_mode="HTML",
            )
    except Exception as e:
        await message.answer(f"❌ Ошибка при получении статистики: {e}")


# --- ОБРАБОТКА МЕДИА ---


@router.message(F.photo)
async def get_photo(message: Message):
    await message.answer(f"ID фотографии: {message.photo[-1].file_id}")
