import os
import re
import uuid
import requests
import json

from util import load_json, save_json

API_KEY = "#SECRET"
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
HEADERS = {
    "Content-Type": "application/json",
    "X-goog-api-key": API_KEY
}

CHAT_ROOT = "./chats"

class Chat:

    def __init__(self, app, id=None):
        self._app = app
        self._id = str(uuid.uuid4())
        self._title = None
        self._messages = list()
        if id is not None:
            self._id = id
            self._load()

    def _file_name(self):
        return f"{CHAT_ROOT}/{self._id}.json"

    def append_model(self, message):
        self._messages.append({
            "role": "model",
            "parts": [
                {
                    "text": message
                }
            ]
        })

    def append_user(self, message):
        self._messages.append({
            "role": "user",
            "parts": [
                {
                    "text": message
                }
            ]
        })

    def step(self, user_input):
        if len(self._messages) == 0:
            self.append_model(self._app.chat_init_message())

        self.append_user(user_input)

        answer = self._post(self._messages)

        self.append_model(answer)
        self._save()

        return answer

    def _post(self, contents):
        post_data = {
            "system_instruction": {
                "parts": [
                    {
                        "text": self._app.chat_system_instruction()
                    }
                ]
            },
            "contents": contents
        }

        response = requests.post(URL, headers=HEADERS, data=json.dumps(post_data))
        response_content = json.loads(response.content)
        return response_content["candidates"][0]["content"]["parts"][0]["text"]

    def _load(self):
        data = load_json(self._file_name())
        self._title = data["title"]
        self._messages = data["messages"]

    def _save(self):
        if self._title is None:
            self._title = self._generate_title()

        save_json(
            self._file_name(), {
            "title": self._title,
            "messages": self._messages
        })

    def _generate_title(self):
        texts = list()
        for i in range(1, len(self._messages)):
            if "parts" in self._messages[i]:
                texts.append(self._messages[i]["parts"][0]["text"])

        return self._post([
            {
                "role": "user",
                "parts": [
                    {
                        "text": self._app.text("generateTitle").format("\n\n".join(texts))
                    }
                ]
            }
        ])

    def get_text(self):
        texts = list()
        for i in range(0, len(self._messages)):
            if "parts" in self._messages[i]:
                texts.append("# {" + self._messages[i]["role"] + "}:")
                texts.append(self._messages[i]["parts"][0]["text"])
                texts.append("")
        texts.pop()
        return "\n".join(texts)

    def delete(self):
        if os.path.isfile(self._file_name()):
            os.remove(self._file_name())


def list_chats():
    chats = list()
    files = os.listdir(CHAT_ROOT)
    for f in files:
        if os.path.isfile(f"{CHAT_ROOT}/{f}"):
            m = re.search("^([0-9a-f]{8}-[0-9a-f]{4}-[0-5][0-9a-f]{3}-[089ab][0-9a-f]{3}-[0-9a-f]{12})\\.json$", f)
            if m is not None:
                j = load_json(f"{CHAT_ROOT}/{f}")
                chats.append({"key": m[1], "label": j["title"], "mod_stamp": os.path.getmtime(f"{CHAT_ROOT}/{f}")})

    sorted(chats, key=lambda item: item["mod_stamp"], reverse=True)
    return chats
