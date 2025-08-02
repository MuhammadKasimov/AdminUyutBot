from aiogram import F, Router
from aiogram.types import Message
from aiogram.filters import Command
from services import courier_service
from states import courier_states
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram import types

router = Router()

@router.message(Command("register_courier"))
async def register_courier(message: Message, state: FSMContext):
    await message.answer("Отправьте имя курьера")
    await state.set_state(courier_states.CourierStates.waiting_for_name);

@router.message(courier_states.CourierStates.waiting_for_name)
async def handle_name(message: Message, state: FSMContext):
    name = message.text

    await state.update_data({
        "name":name
    })
    await state.set_state(courier_states.CourierStates.waiting_for_phonenumber)
    await message.answer("Отправьте номер телефона курьера")

@router.message(courier_states.CourierStates.waiting_for_phonenumber)
async def handle_name(message: Message, state: FSMContext):
        phone_number = message.text

        await state.update_data({
            "phoneNumber":phone_number
        })

        await state.set_state(courier_states.CourierStates.waiting_for_telegramuserid)
        await message.answer("Отправьте Telegram id Курьера узнать его вы можете через @username_to_id_bot")


@router.message(courier_states.CourierStates.waiting_for_telegramuserid)
async def handle_name(message: Message, state: FSMContext):
        user_id = message.from_user.id
        await state.update_data({
            "telegramUserId": int(message.text)
        })

        data = await state.get_data()
        
        await state.clear();
        status = await courier_service.create_courier(data, user_id=user_id)
        print(status)
        if status == 200:
            await message.answer("Курьер успешно создан")
        else:
            await message.answer(f"Произошла ошибка, {status}")

@router.message(Command("delete_courier"))
async def delete_courier(message: Message):
    user_id = message.from_user.id
    couriers = await courier_service.getallcouriers(user_id=user_id)
    text = ""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])

    count = 0
    for i in couriers:
        text += f"{i["name"]} {i["phoneNumber"]}\n"
        count += 1
        button = InlineKeyboardButton(text=str(count), callback_data=f"select_courier_for_delete:{i["id"]}")
        keyboard.inline_keyboard.append([button])

    await message.answer(text=text, reply_markup=keyboard)

@router.callback_query(F.data.startswith(("select_courier_for_delete:")))
async def delete_courier(callback: types.CallbackQuery):
    id = callback.data.split(":")[1]
    user_id = callback.from_user.id

    status = await courier_service.delete_courier(id=id,user_id=user_id)
    if status == 200:
        await callback.message.answer("Курьер успешно удалён")
    else:
        await callback.message.answer(f"Произошла ошибка, {status}")