
from aiogram.fsm.state import State, StatesGroup

class ApplicationForm(StatesGroup):
    full_name = State()
    vacancy = State()
    expected_salary = State()
    work_days = State()
    phone = State()
    note = State()
