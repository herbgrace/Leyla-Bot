from os import getenv

def is_signed_in(userId: int) -> bool:
    # TODO - determine if user is signed in based on discord's userId (look in DB)
    return True

async def save_user(userId: int, card: str, cookie: str) -> None:
    # TODO - save user's information to DB
    print("Boop da boop info saved")

async def delete_user(userId: int) -> bool:
    # TODO - delete user's info from DB
    print("Beep boop info deleted")
    return True

async def get_card_id(userId: int) -> str | None:
    # TODO - get saved card ID from db based on userId
    return getenv("DEV_CARD", None)