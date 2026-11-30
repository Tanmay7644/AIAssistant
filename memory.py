import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")


def save_chat(path,messages):
    os.makedirs(CHAT_FOLDER,exist_ok=True)

    if path is None:
        fileName = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        path = os.path.join(CHAT_FOLDER,f"{fileName}.json")


    data = {
        "title" : messages[0]["content"][:40],
        "updated" : datetime.now().strftime("%Y_%m_%d_%H_%M_%S"),
        "messages" : messages
    }

    # writing temporary file first then replacing it with real file

    temp_path = path + ".tmp"

    with open(temp_path,"w",encoding="utf-8") as f:
        json.dump(data,f,indent=2)

    os.replace(temp_path,path)

    return path

# Load one chat
# def load_chat(path):
#     with open(path,"r",encoding="utf-8") as f:
#         data = json.load(f)

#     return data

def load_chat(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None

# List the saved chats
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []

    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue

        path = os.path.join(CHAT_FOLDER,chat_file_name)
        data = load_chat(path)

        if data is None:
            print(f"Skipped Bugged File {chat_file_name}")
            continue

        
        chats.append(
            {
                "path" : path,
                "title": data.get("title", "(untitled)"),
                "updated": data.get("updated", ""),
                "count" : len(data.get("messages", []))
            }
        )

    chats.sort(key=lambda chat:chat["updated"], reverse=True)

    return chats