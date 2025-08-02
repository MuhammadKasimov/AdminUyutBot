from aiogram import F, Router
from aiogram.types import Message
from aiogram.filters import Command
from services import category_service
from states import menu_states
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram import types
from states import category_states


router = Router()

@router.message(Command("add_category"))
async def register_courier(message: Message, state: FSMContext):
    await message.answer("Отправьте название категории")
    await state.set_state(category_states.CategoryStates.waiting_for_name);


@router.message(category_states.CategoryStates.waiting_for_name)
async def handle_name(message: Message, state: FSMContext):
    user_id = message.from_user.id

    status =  await category_service.create_category(name=message.text, user_id=user_id)

    await state.clear()

    if status == 401:
        await message.answer("Вы не админ")
    elif status == 200:
        await message.answer("Категория создана")


@router.message(Command("edit_category"))
async def handle_edit(message: Message):
    categories = await category_service.getallcategories() 
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for i in categories:
        button = InlineKeyboardButton(text=i["name"], callback_data=f"select_category_for_edit:{i["id"]}")
        keyboard.inline_keyboard.append([button])
    await message.answer("Выберите категорию которую хотите изменить", reply_markup=keyboard)

@router.callback_query(F.data.startswith("select_category_for_edit"))
async def handle_category_name(callback: types.CallbackQuery, state:FSMContext):
    cat_id = callback.data.split(":")[1]    
    print(cat_id)
    await callback.message.answer("Введите новое название")
    await state.update_data({"id": cat_id})

    await state.set_state(category_states.CategoryStates.waiting_for_name_edit)

@router.message(category_states.CategoryStates.waiting_for_name_edit)
async def edit_category(message: Message, state: FSMContext):
    user_id = message.from_user.id

    data = await state.get_data()
    
    status =  await category_service.update_category(id=data["id"], name=message.text, user_id=user_id)

    await state.clear()

    if status == 401:
        await message.answer("Вы не админ")
    elif status == 200:
        await message.answer("Категория обновлена")
    
    else:
        await message.answer("Произошла ошибка со стороны сервера")
    
@router.message(Command("delete_category"))
async def handle_edit(message: Message):
    categories = await category_service.getallcategories() 

    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    for i in categories:
        button = InlineKeyboardButton(text=i["name"], callback_data=f"select_category_for_delete:{i["id"]}")
        keyboard.inline_keyboard.append([button])

    await message.answer("Выберите категорию которую хотите удалить", reply_markup=keyboard)

@router.callback_query(F.data.startswith("select_category_for_delete"))
async def handle_category_name(callback: types.CallbackQuery):
    order_id = callback.data.split(":")[1]    
    user_id = callback.from_user.id
    status = await category_service.delete_category(id=order_id, user_id=user_id)
    
    if status == 200:
        await callback.message.answer("Категория удалена")
    elif status == 401:
        await callback.message.answer("Вы не админ")
    else:
        await callback.message.answer("Произошсла ошибка на стороне сервера")

@router.message(Command("categories"))
async def get_categories(message: Message):
    categories = await category_service.getallcategories() 
    print(categories)
    text = ""
    count = 0
    for i in categories:
        count += 1
        text += f"{count}: {i["name"]}\n"
        
    await message.answer(text=text)