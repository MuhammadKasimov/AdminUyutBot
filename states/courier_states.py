from aiogram.fsm.state import State, StatesGroup

class CourierStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_phonenumber = State()
    waiting_for_telegramuserid = State()
    waiting_for_delete = State()