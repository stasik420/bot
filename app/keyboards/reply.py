
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

feedback_button = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Залишити відгук")]],
    resize_keyboard=True
)


def vacancy_keyboard(vacancies: list[dict]) -> ReplyKeyboardMarkup:
    """
    vacancies: список словарей с ключами 'title' и 'id'
    """
    buttons = [[KeyboardButton(v['title'])] for v in vacancies]
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


phone_button = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton("Надіслати номер телефону", request_contact=True)]],
    resize_keyboard=True
)
