from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from sqlalchemy.future import select

from app.states import ApplicationForm
from app.models.user import User
from app.models.vacancy import Vacancy
from app.models.application import Application
from database import async_session
from app.keyboards.reply import feedback_button, vacancy_keyboard, phone_button

router = Router()


@router.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    async with async_session() as session:
        result = await session.execute(select(User).filter_by(telegram_id=message.from_user.id))
        user = result.scalar_one_or_none()
        if not user:
            new_user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                full_name=message.from_user.full_name
            )
            session.add(new_user)
            await session.commit()
    await message.answer("Вітаю! Можете залишити відгук на вакансію:", reply_markup=feedback_button)


@router.message(lambda message: message.text == "Залишити відгук")
async def start_application(message: types.Message, state: FSMContext):
    await message.answer("Введіть ваше повне ім'я:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(ApplicationForm.full_name)


@router.message(ApplicationForm.full_name)
async def process_full_name(message: types.Message, state: FSMContext):
    await state.update_data(full_name=message.text)
    async with async_session() as session:
        result = await session.execute(select(Vacancy).filter_by(active=True))
        vacancies = result.scalars().all()
    if not vacancies:
        await message.answer("Наразі немає активних вакансій. Спробуйте пізніше.")
        await state.clear()
        return
    # Формируем клавиатуру через функцию из reply.py
    vacancy_keyboard_obj = vacancy_keyboard([{'title': v.title, 'id': v.id} for v in vacancies])
    await message.answer("Оберіть вакансію:", reply_markup=vacancy_keyboard_obj)
    await state.update_data(vacancy_list={v.title: v.id for v in vacancies})
    await state.set_state(ApplicationForm.vacancy)


@router.message(ApplicationForm.vacancy)
async def process_vacancy(message: types.Message, state: FSMContext):
    data = await state.get_data()
    vacancy_list = data.get("vacancy_list", {})
    selected = message.text
    if selected not in vacancy_list:
        await message.answer("Будь ласка, оберіть вакансію зі списку.")
        return
    await state.update_data(vacancy_id=vacancy_list[selected])
    await message.answer("Введіть очікувану заробітну плату:")
    await state.set_state(ApplicationForm.expected_salary)


@router.message(ApplicationForm.expected_salary)
async def process_salary(message: types.Message, state: FSMContext):
    await state.update_data(expected_salary=message.text)
    await message.answer("Введіть дні, в які ви можете працювати (наприклад, Пн-Пт):")
    await state.set_state(ApplicationForm.work_days)


@router.message(ApplicationForm.work_days)
async def process_work_days(message: types.Message, state: FSMContext):
    await state.update_data(work_days=message.text)
    await message.answer("Надішліть ваш номер телефону:", reply_markup=phone_button)
    await state.set_state(ApplicationForm.phone)


@router.message(ApplicationForm.phone)
async def process_phone(message: types.Message, state: FSMContext):
    if message.contact:
        phone_number = message.contact.phone_number
    else:
        await message.answer("Будь ласка, використайте кнопку для надсилання контакту.")
        return
    await state.update_data(phone=phone_number)
    await message.answer("Можете додати додаткову інформацію про себе (необов'язково):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(ApplicationForm.note)


@router.message(ApplicationForm.note)
async def process_note(message: types.Message, state: FSMContext):
    await state.update_data(note=message.text)
    data = await state.get_data()
    async with async_session() as session:
        application = Application(
            user_id=(await session.execute(select(User.id).filter_by(telegram_id=message.from_user.id))).scalar_one(),
            vacancy_id=data.get('vacancy_id'),
            expected_salary=data.get('expected_salary'),
            work_days=data.get['work_days'],
            phone=data.get('phone'),
            note=data.get('note', ''),
            status="очікує"
        )
        session.add(application)
        await session.commit()
    await message.answer("Дякуємо! Ваш відгук надіслано адміністрації.")
    await state.clear()

