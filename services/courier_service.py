from aiohttp import ClientSession

user_tokens = {}

COURIER_URL = "https://backend.uyut.kr/courier"

async def getallcouriers(user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.get(
            COURIER_URL,
            headers={"Authorization": f"Bearer {token}"}
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await getallcouriers(user_id)
            return res
        return await resp.json();

async def create_courier(data,user_id):
    print("test")
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.post(
            f"{COURIER_URL}/register",
            headers={"Authorization": f"Bearer {token}"},
            json=data
        )
        if (resp.status == 401):
            await login(user_id=user_id)
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await create_courier(data,user_id)
            return res
        print(await resp.text())
        return resp.status;

async def update_courier(id, name, phone_number, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.put(
            f"{COURIER_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"},
            json={ "name": name, "phoneNumber": phone_number}
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            update_courier(name, user_id)
        return resp.status;


async def delete_courier(id, user_id):
    token = user_tokens.get(user_id)
    async with ClientSession() as session:
        resp = await session.delete(
            f"{COURIER_URL}/{id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        if (resp.status == 401):
            stat = await login(user_id=user_id)
            if (stat == 404):
                return 401
            res = await delete_courier(id, user_id)
            return res
        return resp.status;


async def login(user_id):
    async with ClientSession() as session:
        resp = await session.post(
            "https://backend.uyut.kr/user/login",
            json={"telegramUserId": user_id}
        )
        status = resp.status
        result = await resp.text()
        print(result)
        print(status)
        if status == 200:
            user_tokens[user_id] = result
        return status