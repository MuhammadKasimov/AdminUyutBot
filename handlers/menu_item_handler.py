import hashlib
from aiogram import F, Bot, Router
from aiogram.types import Message
from aiogram.filters import Command
from config import BOT_TOKEN
from services import menuitem_service
from services import category_service
from states import menu_states
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram import types
import aiohttp
router = Router()

bot = Bot(token=BOT_TOKEN)

@router.message(Command("add_menuitem"))
async def register_courier(message: Message, state: FSMContext):
    await message.answer("Отправьте название позиции")
    await state.update_data({ "mode":"add" })
    await state.set_state(menu_states.MenuStates.waiting_for_name);

@router.message(menu_states.MenuStates.waiting_for_name)
async def handle_name(message: Message, state: FSMContext):
    name = message.text
    await state.update_data({
        "name":name
    })
    await message.answer("Введите описание позиции")
    await state.set_state(menu_states.MenuStates.waiting_for_description)

@router.message(menu_states.MenuStates.waiting_for_description)
async def handle_description(message: Message, state: FSMContext):
    name = message.text
    await state.update_data({
        "description":name
    })
    await message.answer("Введите цену позиции")
    await state.set_state(menu_states.MenuStates.waiting_for_price)


@router.message(menu_states.MenuStates.waiting_for_price)
async def handle_price(message: Message, state: FSMContext):
    price = int(message.text)
    await state.update_data({
        "price":price
    })
    await message.answer("Отправьте изображение")
    await state.set_state(menu_states.MenuStates.waiting_for_image)
    
@router.message(menu_states.MenuStates.waiting_for_image, F.photo)
async def handle_image(message: Message, state: FSMContext):
    photo = message.photo[-1]

    await state.update_data({"image": photo})
    categories = await category_service.getallcategories() 
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])

    for i in categories:
        button = InlineKeyboardButton(text=i["name"], callback_data=f"select_cat_for_menu:{i['id']}")
        keyboard.inline_keyboard.append([button])
    
    await message.answer("Выберите категорию", reply_markup=keyboard)


@router.callback_query(F.data.startswith("select_cat_for_menu"))
async def handle_category(callback: types.CallbackQuery,state: FSMContext):
    category_id = callback.data.split(":")[1]
    await state.update_data({
            "categoryId":category_id
        })
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Да", callback_data="isset:true"),
                InlineKeyboardButton(text="Нет", callback_data="isset:false"),
            ]
        ]
    )
    await callback.message.answer(text="Это сет?", reply_markup=keyboard);

@router.callback_query(F.data.startswith("isset"))
async def handle_isset(callback: types.CallbackQuery,state: FSMContext):
    isset = callback.data.split(":")[1] == "true"
    print(isset)
    print(callback.data.split(":")[1])
    await state.update_data({
            "isSet":isset
        })
    user_id = callback.from_user.id
    if isset:
        items = await menuitem_service.getall_menuitems()
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])

        count = 0
        row_count = 0
        text = ""
        buttons = []
        for i in items:
            count += 1
            text += f"{count}: {i['name']}\n"
            button = InlineKeyboardButton(
                text=str(count),
                callback_data=f"select_menuitem_forset:{i['id']}"
            )

            buttons.append(button)
            row_count += 1

            # When 5 buttons are in a row, add them to the keyboard
            if row_count == 5:
                keyboard.inline_keyboard.append(buttons)
                buttons = []  # Reset the row
                row_count = 0

        # If there are remaining buttons (less than 5), append them too
        if buttons:
            keyboard.inline_keyboard.append(buttons)
        
        keyboard.inline_keyboard.append([InlineKeyboardButton(text="Готово", callback_data="readytosend")])
        await callback.message.answer(text=f"Выберите позицию для сета\n{text}", reply_markup=keyboard)
        await state.set_state()
    else:
        data = await state.get_data();
        print(data)
        if data["mode"] == "add":
            image = data["image"]
            file = await bot.get_file(image.file_id)  # Get file path from Telegram
            file_path = file.file_path

            # Download file from Telegram
            file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
            
            image_bytes = []
            async with aiohttp.ClientSession() as session:
                async with session.get(file_url) as resp:
                    image_bytes = await resp.read()

            async with aiohttp.ClientSession() as session:
                async with session.get(file_url) as resp:
                    image_bytes = await resp.read()


            res = await menuitem_service.create_menuitem(name=data["name"], 
                                                        description=data["description"],
                                                        is_set=data["isSet"], 
                                                        price=data["price"],
                                                        category_id=data["categoryId"],
                                                        set_items=None,
                                                        image=image_bytes,
                                                        user_id=user_id)
            if res == 401:
                await callback.message.answer("Вы не админ")
            elif res == 200:
                await callback.message.answer("Позиция создана успешно")
            else:
                await callback.message.answer(f"Ошибка {res}")
        if data["mode"] == "edit":
            await state.update_data({
                "isSet":False
            })
            data = await state.get_data();
            image = data["image"]
            file = await bot.get_file(image.file_id)  # Get file path from Telegram
            file_path = file.file_path

            # Download file from Telegram
            file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
            
            image_bytes = []
            async with aiohttp.ClientSession() as session:
                async with session.get(file_url) as resp:
                    image_bytes = await resp.read()

            async with aiohttp.ClientSession() as session:
                async with session.get(file_url) as resp:
                    image_bytes = await resp.read()


            res = await menuitem_service.update_menuitem(id=data["id"],
                                                        name=data["name"], 
                                                        description=data["description"],
                                                        is_set=data["isSet"], 
                                                        price=data["price"],
                                                        category_id=data["categoryId"],
                                                        set_items=None,
                                                        image=image_bytes,
                                                        user_id=user_id)
            if res == 401:
                await callback.message.answer("Вы не админ")
            elif res == 200:
                await callback.message.answer("Позиция создана успешно")
            else:
                await callback.message.answer(f"Ошибка {res}")
                
        await state.clear()


@router.callback_query(F.data.startswith("select_menuitem_forset"))
async def handle_includeitem(callback: types.CallbackQuery,state: FSMContext):
    menuitem_id = callback.data.split(":")[1]
    
    
    data = await state.get_data();
    if ("inlcudedItems" in data):
        included_items = data["inlcudedItems"]
        included_items.append({"includeItemId": menuitem_id, "isReplaceable": False});
        await state.update_data({"inlcudedItems": included_items});
    else:
        included_items = [{"includeItemId": menuitem_id, "isReplaceable": False}]
        await state.update_data({"inlcudedItems": included_items});

    keyboard = InlineKeyboardMarkup(inline_keyboard= [
                [InlineKeyboardButton(text="Да", callback_data=f"rep:1:{menuitem_id}"),
                InlineKeyboardButton(text="Нет", callback_data=f"rep:0")]
            ])
    
    await callback.message.answer(text="Можно ли выбрать другие опции?", reply_markup=keyboard);
    
@router.callback_query(F.data.startswith("rep"))
async def handle_isreplacable(callback: types.CallbackQuery,state: FSMContext):
    is_replaseable = callback.data.split(":")[1] == "1"

    if (is_replaseable):
        menu_item_id = callback.data.split(":")[2]

        data = await state.get_data();
        included_items = data["inlcudedItems"]
        for i in included_items:
            if (i["includeItemId"] == menu_item_id):
                i["isReplaceable"] = True

        print(included_items)

        await state.update_data({"inlcudedItems": included_items})

        items = await menuitem_service.getall_menuitems()
        keyboard = InlineKeyboardMarkup(inline_keyboard=[])

        count = 0
        row_count = 0
        buttons = []
        text = ""
        for i in items:
            count += 1
            text += f"{count}: {i['name']}\n"
            short_id = hashlib.md5(menu_item_id.encode()).hexdigest()[:10]
            button = InlineKeyboardButton(
                text=str(count),
                callback_data=f"sro:{i['id']}:{short_id}"
            )

            buttons.append(button)
            row_count += 1

            # When 5 buttons are in a row, add them to the keyboard
            if row_count == 5:
                keyboard.inline_keyboard.append(buttons)
                buttons = []  # Reset the row
                row_count = 0

        # If there are remaining buttons (less than 5), append them too
        if buttons:
            keyboard.inline_keyboard.append(buttons)

        keyboard.inline_keyboard.append([InlineKeyboardButton(text="Готово", callback_data="readytosend")])
        await callback.message.answer(f"Выберите что добавить\n{text}", reply_markup=keyboard);
    else:
        callback.answer("Позиция добавлена в сет")

@router.callback_query(F.data.startswith("sro"))
async def handle_replacementoption(callback: types.CallbackQuery, state: FSMContext):
    replacementOption = callback.data.split(":")[1]
    menu_item_id = callback.data.split(":")[2]
    data = await state.get_data();
    included_items = data["inlcudedItems"]
    for i in included_items:
        short_id = hashlib.md5(i["includeItemId"].encode()).hexdigest()[:10]
        if (short_id == menu_item_id):
            if ("replacementOptions" in i):
                i["replacementOptions"].append({"replacementMenuItemId":replacementOption})
            else:
                i["replacementOptions"] = []
                i["replacementOptions"].append({"replacementMenuItemId":replacementOption})

    print(included_items)
    await state.update_data({"inlcudedItems": included_items})

    await callback.answer("Добавлено")

@router.callback_query(F.data.startswith("readytosend"))
async def handle_replacementoption(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    image = data["image"]
    user_id = callback.from_user.id;
    file = await bot.get_file(image.file_id)  # Get file path from Telegram
    file_path = file.file_path

    # Download file from Telegram
    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
    
    image_bytes = []
    async with aiohttp.ClientSession() as session:
        async with session.get(file_url) as resp:
            image_bytes = await resp.read()

    async with aiohttp.ClientSession() as session:
        async with session.get(file_url) as resp:
            image_bytes = await resp.read()
    if data["mode"] == "add":
        status = await menuitem_service.create_menuitem(name=data["name"], 
                                                    description=data["description"],
                                                    is_set=data["isSet"], 
                                                    price=data["price"],
                                                    category_id=data["categoryId"],
                                                    set_items=data["inlcudedItems"],
                                                    image=image_bytes,
                                                    user_id=user_id
                                                    );
        if (status == 401):
            await callback.message.answer("Вы не админ")
        if (status == 200):
            await callback.message.answer("Позиция успешно добавлена")
        else:
            await callback.message.answer(f"Ошибка: {status}")
    elif data["mode"] == "edit":
        status = await menuitem_service.update_menuitem(id=data["id"],
                                                    name=data["name"], 
                                                    description=data["description"],
                                                    is_set=data["isSet"], 
                                                    price=data["price"],
                                                    category_id=data["categoryId"],
                                                    set_items=data["inlcudedItems"],
                                                    image=image_bytes,
                                                    user_id=user_id
                                                    );
        if (status == 401):
            await callback.message.answer("Вы не админ")
        if (status == 200):
            await callback.message.answer("Позиция успешно обновлена")
        else:
            await callback.message.answer(f"Ошибка: {status}")
    await state.clear();

@router.message(Command("edit_menuitem"))
async def handle_edit(message: Message):
    items = await menuitem_service.getall_menuitems()
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    buttons = []
    count = 0
    row_count = 0
    text = ""
    for i in items:
        count += 1
        text += f"{count}: {i['name']}\n"
        button = InlineKeyboardButton(
            text=str(count),
            callback_data=f"select_menu_for_edit:{i['id']}"
        )

        buttons.append(button)
        row_count += 1

        # When 5 buttons are in a row, add them to the keyboard
        if row_count == 5:
            keyboard.inline_keyboard.append(buttons)
            buttons = []  # Reset the row
            row_count = 0

    if buttons:
        keyboard.inline_keyboard.append(buttons)
    await message.answer(f"Выберите позицию которую хотите изменить\n{text}", reply_markup=keyboard)

@router.callback_query(F.data.startswith("select_menu_for_edit"))
async def handle_id(callback: types.CallbackQuery, state: FSMContext):
    menuid = callback.data.split(":")[1]
    await callback.message.answer("Отправьте название позиции");
    await state.update_data({"id": menuid})
    await state.update_data({"mode": 'edit'})
    await state.set_state(menu_states.MenuStates.waiting_for_name);

@router.message(Command("delete_menuitem"))
async def handle_edit(message: Message):
    items = await menuitem_service.getall_menuitems()
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    buttons = []
    count = 0
    row_count = 0
    text = ""
    for i in items:
        count += 1
        text += f"{count}: {i['name']}\n"
        button = InlineKeyboardButton(
            text=str(count),
            callback_data=f"select_menuitem_for_delete:{i['id']}"
        )

        buttons.append(button)
        row_count += 1

        # When 5 buttons are in a row, add them to the keyboard
        if row_count == 5:
            keyboard.inline_keyboard.append(buttons)
            buttons = []  # Reset the row
            row_count = 0

    if buttons:
        keyboard.inline_keyboard.append(buttons)
    await message.answer(text=f"Выберите позицию которую хотите удалить\n{text}", reply_markup=keyboard)


@router.callback_query(F.data.startswith("select_menuitem_for_delete"))
async def handle_category_name(callback: types.CallbackQuery):
    order_id = callback.data.split(":")[1]    
    user_id = callback.from_user.id
    status = await menuitem_service.delete_menuitem(id=order_id, user_id=user_id)
    
    if status == 200:
        await callback.message.answer("Позиция удалена")
    elif status == 401:
        await callback.message.answer("Вы не админ")
    else:
        await callback.message.answer("Произошла ошибка на стороне сервера")

@router.message(Command("menuitems"))
async def get_categories(message: Message):
    categories = await menuitem_service.getall_menuitems() 
    print(categories)
    text = ""
    count = 0
    for i in categories:
        count += 1
        text += f"{count}: {i["name"]}\n"
        
    await message.answer(text=text)