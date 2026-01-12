from aiogram import Router, types
from sqlalchemy.future import select
from database import async_session
from app.models.application import Application
from app.models.user import User
from app.keyboards.inline import application_keyboard

router = Router()
ADMIN_ID = 123456789  # сюда свой telegram id администратора

async def notify_admin(application: Application):
    """Обробка заявки админістратору"""
    async with async_session() as session:
        user = await session.get(User, application.user_id)
        keyboard = application_keyboard(application.id)
        await bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                f"Нова заявка:\n\n"
                f"Кандидат: {user.full_name}\n"
                f"Вакансія: {application.vacancy_id}\n"
                f"Очікувана зарплата: {application.expected_salary}"
            ),
            reply_markup=keyboard
        )


@router.callback_query(lambda c: c.data and c.data.startswith("accept:"))
async def accept_application(callback: types.CallbackQuery):
    """Обробка прийняття заявки"""
    app_id = int(callback.data.split(":")[1])
    async with async_session() as session:
        application = await session.get(Application, app_id)
        application.status = "прийнята"
        await session.commit()
        user = await session.get(User, application.user_id)
        await callback.message.edit_text(
            f"Заявка прийнята.\nКонтакт кандидата:\nТелефон: {application.phone}\nTelegram: @{user.username}"
        )


@router.callback_query(lambda c: c.data and c.data.startswith("reject:"))
async def reject_application(callback: types.CallbackQuery):
    """Обробка вiдхилення заявки"""
    app_id = int(callback.data.split(":")[1])
    async with async_session() as session:
        application = await session.get(Application, app_id)
        application.status = "відхилена"
        await session.commit()
        await callback.message.edit_text("Заявка відхилена.")

