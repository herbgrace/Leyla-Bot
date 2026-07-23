from os import getenv
from pymongo import MongoClient # type: ignore
from dotenv import load_dotenv # type: ignore

# DB Format:
# userId (Discord ID): 12345, (Unique for each person)
# data: {
#   card: "1234567",
#   cookie: "s.cookie" 
# }
# Everything gets deleted when a user signs out

try:
    load_dotenv()
    client: MongoClient = MongoClient(getenv("MONGO_URL", ""))
    db = client[getenv("MONGO_DB", "")]
    collection = db[getenv("MONGO_COLLECTION", "")]
    print("Successfully connected to MongoDB!")
except Exception as e:
    print("Unable to connect to MongoDB")
    print(e)

def __find_user(userId: int) -> dict | None:
    return collection.find_one({"_id": userId})

def is_signed_in(userId: int) -> bool:
    user = __find_user(userId)
    return user != None

def save_user(userId: int, card: str, cookie: str) -> bool:
    user: dict = {
        "_id": userId,
        "data": {
            "card": card,
            "cookie": cookie
        }
    }
    res = collection.insert_one(user)
    return res.inserted_id != None

def delete_user(userId: int) -> bool:
    res = collection.delete_one({"_id": userId})
    return res.deleted_count >= 1

def get_card_id(userId: int) -> str | None:
    user = __find_user(userId)
    if user == None:
        return None

    return user.get("data", {}).get("card", None)

def get_cookie(userId: int) -> str | None:
    user = __find_user(userId)
    if user == None:
        return None

    return user.get("data", {}).get("cookie", None)