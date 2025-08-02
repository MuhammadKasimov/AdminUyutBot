import asyncio
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import menu_item_handler, category_handler, courier_handler
from aiogram.fsm.storage.memory import MemoryStorage

from aiogram.types import BotCommand

commands = [
    BotCommand(command="start", description="Запуск бота"),
    BotCommand(command="categories", description="Посмотреть категории"),
    BotCommand(command="delete_category", description="Удалить категорию"),
    BotCommand(command="edit_category", description="Измененить категорию"),
    BotCommand(command="add_category", description="Добавить новую категорию"),
    BotCommand(command="register_courier", description="Зарегестрировать нового курьера"),
    BotCommand(command="delete_courier", description="Удалить курьера"),
    BotCommand(command="menuitems", description="Посмотреть позиции"),
    BotCommand(command="delete_menuitem", description="Удалить позицию"),
    BotCommand(command="edit_menuitem", description="Измененить позицию"),
    BotCommand(command="add_menuitem", description="Добавить новую позицию")
]

async def main():
    bot = Bot(token=BOT_TOKEN)
    
    dp = Dispatcher(storage=MemoryStorage())
    menu_item_handler.bot = bot;
    dp.include_router(menu_item_handler.router)
    dp.include_router(category_handler.router)
    dp.include_router(courier_handler.router)
    await bot.set_my_commands(commands)

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
