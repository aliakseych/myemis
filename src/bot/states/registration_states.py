from aiogram.fsm.state import StatesGroup, State


class RegistrationStates(StatesGroup):
    """User registration states."""
    cred_login = State()
    cred_password = State()
    choose_lessons = State()
    choose_min_gpa = State()
    choose_min_mark = State()


class SettingsStates(StatesGroup):
    """Settings flow states."""
    logout_confirm = State()
    change_subjects = State()
