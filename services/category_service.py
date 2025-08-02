from aiohttp import ClientSession

user_tokens = {}

CATEGORY_URL = "https://backend.uyut.kr/category"

async def getallcategories():
    async with ClientSession() as session:
        resp = await session.get(
            f"{CATEGORY_URL}/stock",
        )
        print(resp.status)
        return await resp.json()

async def create_category(name, user_id):
    token = user_tokens.get(user_id)
    print("In 2")
    async with ClientSession() as session:
        resp = await session.post(
            CATEGORY_URL,
            headers={"Authorization": f"Bearer {token}"},
            json={ "name": name, "categoryFor": 0 }
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            print(stat)
            if (stat == 404):
                return 401
            res = await create_category(name, user_id)
            return res
        return resp.status

async def update_category(id, name, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.put(
            f"{CATEGORY_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"},
            json={ "name": name, "categoryFor": 0 }
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await update_category(id,name, user_id)
            return res
        return resp.status


async def delete_category(id, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        print(id)
        resp = await session.delete(
            f"{CATEGORY_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            print(stat)
            if (stat == 404):
                return 401
            res = await delete_category(id, user_id)
            print(res)
            return res
        return resp.status


async def login(user_id):
    async with ClientSession() as session:
        resp = await session.post(
            "https://backend.uyut.kr/user/login",
            json={"telegramUserId": user_id}
        )
        status = resp.status
        result = await resp.text()
        if status == 200:
            user_tokens[user_id] = result
        return status