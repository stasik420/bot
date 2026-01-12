from aiogram import types

def application_keyboard(application_id: int) -> types.InlineKeyboardMarkup:
    """Inline-клавиатура для заявки с кнопками Прийняти/Відхилити"""
    return types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="Прийняти", callback_data=f"accept:{application_id}")],
        [types.InlineKeyboardButton(text="Відхилити", callback_data=f"reject:{application_id}")]
    ])
