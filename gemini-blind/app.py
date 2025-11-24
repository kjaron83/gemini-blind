import os
import sys
import re
import uuid

from pynput import keyboard

from util import prnt, load_json, save_json, KeyReader
from chat import list_chats, Chat

CONFIG_ROOT = "./config"

class App:

    def __init__(self):
        self._id = None
        self._user = None
        self._language = "hu"
        self._load_configs()

        self._languages = self._load_languages()
        self._commands = self._load_commands()
        self._texts = self._load_texts()

        self._chat = Chat(self)

    def _load_configs(self):
        file_name = f"{CONFIG_ROOT}/config.json"
        if os.path.isfile(file_name):
            config = load_json(file_name)
            self._id = config["id"]
            self._user = config["user"]
            self._language = config["language"]

    def _save_configs(self):
        save_json(f"{CONFIG_ROOT}/config.json", {
            "id": self._id,
            "user": self._user,
            "language": self._language
        })

    def _load_languages(self):
        languages = list()
        files = os.listdir(CONFIG_ROOT)
        for f in files:
            if os.path.isfile(f"{CONFIG_ROOT}/{f}"):
                m = re.search("commands\\.([a-z]+)\\.json", f)
                if m is not None:
                    j = load_json(f"{CONFIG_ROOT}/{f}")
                    languages.append({"key": m[1], "label": j["language"]})
        return languages

    def _load_commands(self):
        return load_json(f"{CONFIG_ROOT}/commands.{self._language}.json")["commands"]

    def _load_texts(self):
        return load_json(f"{CONFIG_ROOT}/texts.{self._language}.json")

    def _get_command(self, input):
        if not input.startswith("/"):
            return None

        for key, item in self._commands.items():
            if item["command"] == input:
                return key

        return "unknown"

    def text(self, key):
        return self._texts[key]

    def introduction(self):
        if self._user is not None:
            self._chat = Chat(self)
            return

        while True:
            prnt(self.text("introduction"))
            user_input = input().strip()
            cmd = self._get_command(user_input)
            if "exit" == cmd:
                self.bye()
            if len(user_input) == 0:
                continue
            self._user = user_input
            self._id = str(uuid.uuid4())
            self._save_configs()
            self._chat = Chat(self)
            break

    def greetings(self):
        prnt(self.text("greetings").format(self._user))

    def bye(self):
        prnt(self.text("bye"))
        sys.exit(0)

    def _help(self):
        for item in self._commands.values():
            prnt(f"{item['command']}: {item['description']}")
        prnt()

    def _unknown(self):
        prnt(self.text("unknown"))

    def _multiline(self):
        prnt(self.text("multilineStarted"))
        inputs = list()
        while True:
            user_input = input().strip()
            cmd = self._get_command(user_input)
            if "multiline" == cmd:
                break
            inputs.append(user_input)
        prnt(self.text("multilineEnded"))
        return "\n".join(inputs)

    def _choose(self, items, label="label"):
        numbers = [str(i) for i in range(10)]
        inputs = list()
        reader = KeyReader()

        prnt(self.text("chooseStarted"))
        for i, item in enumerate(items):
            prnt(f"{i}: {item[label]}")
            while True:
                key = reader.read_key()
                if isinstance(key, keyboard.Key):
                    if "esc" == key.name:
                        return None
                    elif "space" == key.name:
                        break
                    elif "backspace" == key.name:
                        if len(inputs) > 0:
                            inputs.pop()
                    elif "enter" == key.name:
                        if len(inputs) == 0:
                            return item
                        else:
                            index = int("".join(inputs))
                            return items[index]
                elif isinstance(key, keyboard.KeyCode) and key.char in numbers:
                    inputs.append(key.char)

        prnt(self.text("chooseEnded"))
        while True:
            key = reader.read_key()
            if isinstance(key, keyboard.Key):
                if "esc" == key.name:
                    return None
                elif "backspace" == key.name:
                    if len(inputs) > 0:
                        inputs.pop()
                elif "enter" == key.name:
                    if len(inputs) == 0:
                        return item
                    else:
                        index = int("".join(inputs))
                        return items[index]
            elif isinstance(key, keyboard.KeyCode) and key.char in numbers:
                inputs.append(key.char)

    def _change_language(self):
        try:
            language = self._choose(self._languages)
            if language is None:
                prnt(self.text("languageChangeCancel"))
            else:
                prnt(self.text("languageChangeBefore"))
                self._language = language["key"]
                self._commands = self._load_commands()
                self._texts = self._load_texts()
                self._save_configs()
                prnt(self.text("languageChangeAfter"))
        except Exception as e:
            prnt(self.text("changeLanguageError"))

    def _change_chat(self):
        try:
            c = self._choose(list_chats())
            if c is None:
                prnt(self.text("chatChangeCancel"))
            else:
                self._chat = Chat(self, c["key"])
                prnt(self.text("chatChangeBefore").format(c["label"]))
                user_input = input().strip()
                if self.text("confirm") == user_input:
                    txt = self._chat.get_text()
                    prnt(txt.format(user=self._user, model="Gemini"))
                    prnt(self.text("chatChangeAfter"))
        except Exception as e:
            prnt(self.text("changeChatError"))

    def _new_chat(self):
        self._chat = Chat(self)
        prnt(self.text("newChatAfter"))

    def _delete_chat(self):
        try:
            prnt(self.text("chatDeleteBefore"))
            user_input = input().strip()
            if self.text("confirm") == user_input:
                self._chat.delete()
                prnt(self.text("chatDeleteAfter"))
                self._new_chat()
            else:
                prnt(self.text("chatDeleteCancel"))
        except Exception as e:
            prnt(self.text("changeDeleteError"))

    def chat_system_instruction(self):
        return self.text("systemInstruction")

    def chat_init_message(self):
        return self.text("initModelChat").format(self._user)

    def loop(self):

        while True:
            user_input = input().strip()
            cmd = self._get_command(user_input)
            if "exit" == cmd:
                break
            if "help" == cmd:
                self._help()
                continue
            if "unknown" == cmd:
                self._unknown()
                continue
            if "multiline" == cmd:
                user_input = self._multiline()
                cmd = None
            if "language" == cmd:
                self._change_language()
                continue
            if "history" == cmd:
                self._change_chat()
                continue
            if "new" == cmd:
                self._new_chat()
                continue
            if "delete" == cmd:
                self._delete_chat()
                continue

            if cmd is None and len(user_input) > 0:
                answer = self._chat.step(user_input)
                prnt(answer)