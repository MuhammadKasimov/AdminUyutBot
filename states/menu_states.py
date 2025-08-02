from aiogram.fsm.state import State, StatesGroup

class MenuStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_description = State()
    waiting_for_price = State()
    waiting_for_isset = State()
    waiting_for_categoryid = State()
    waiting_for_setitems = State()
    waitiing_for_included_item = State()
    waiting_for_isreplaceable = State()
    waiting_for_replacementitem = State()
    waiting_for_image = State()