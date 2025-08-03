from aiohttp import ClientSession, FormData

user_tokens = {}

MENU_ITEM_URL = "https://backend.uyut.kr/menu-item"

async def getall_menuitems():
    async with ClientSession() as session:
        resp = await session.get(
            MENU_ITEM_URL
        )
        return await resp.json();

async def create_menuitem(name, description, price, is_set, category_id, set_items, image, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        form = FormData()
        form.add_field("name", name)
        form.add_field("description", description)
        form.add_field("price", str(price))
        form.add_field("isSet", str(is_set))
        form.add_field("categoryId", category_id)
        count = 0
        if is_set:
            for i in set_items:
                form.add_field(f"setItems[{count}].includedItemId", i["includeItemId"])
                form.add_field(f"setItems[{count}].isReplaceable", str(i["isReplaceable"]))
                count2 = 0
                if (i["isReplaceable"]):
                    for j in i["replacementOptions"]:
                        form.add_field(f"setItems[{count}].replacementOptions[{count2}].replacementMenuItemId",j["replacementMenuItemId"])
                        count2 +=1
                count += 1    
        form.add_field("image", image, filename="image.png", content_type="multipart/form-data")
        resp = await session.post(
            MENU_ITEM_URL,
            headers={"Authorization": f"Bearer {token}"},
            data=form
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await create_menuitem(name, description, price, is_set, category_id, set_items, image, user_id)
            return res
        print(await resp.text())
        return resp.status;

async def update_menuitem(id, name, description, price, is_set, category_id, set_items, image, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        form = FormData()
        form.add_field("name", name)
        form.add_field("description", description)
        form.add_field("price", str(price))
        form.add_field("isSet", str(is_set))
        form.add_field("categoryId", category_id)
        count = 0
        
        if is_set:
            for i in set_items:
                form.add_field(f"setItems[{count}].includedItemId", i["includeItemId"])
                form.add_field(f"setItems[{count}].isReplaceable", str(i["isReplaceable"]))
                count2 = 0
                if (i["isReplaceable"]):
                    for j in i["replacementOptions"]:
                        form.add_field(f"setItems[{count}].replacementOptions[{count2}].replacementMenuItemId",j["replacementMenuItemId"])
                        count2 +=1
                count += 1    
        form.add_field("image", image, filename="image.png", content_type="multipart/form-data")
        
        resp = await session.put(
            f"{MENU_ITEM_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"},
            data=form
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await update_menuitem(id, name, description, price, is_set, category_id, set_items, image, user_id)
            return res 
        print(await resp.text())
        return resp.status;

async def delete_menuitem(id, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.delete(
            f"{MENU_ITEM_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await delete_menuitem(id, user_id)
            return res
        return resp.status;


async def login(user_id):
    async with ClientSession() as session:
        print("in")
        resp = await session.post(
            "https://backend.uyut.kr/user/login",
            json={"telegramUserId": user_id}
        )
        status = resp.status
        result = await resp.text()
        if status == 200:
            user_tokens[user_id] = result
        print(status)
        return status

