import json
import shutil
import os
import sys
import textwrap
from pynput import keyboard

COLUMNS = None

def prnt(s=None):
    if s is None:
        s = ""

    global COLUMNS
    if COLUMNS is None:
        try:
            COLUMNS = shutil.get_terminal_size(fallback=(80, 24)).columns
        except:
            COLUMNS = 80

    for line in s.split("\n"):
        print(textwrap.fill(line, width=COLUMNS))

def load_json(file_name):
    try:
        with open(file_name, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        prnt(f"Error: The file '{file_name}' was not found.")
        exit(1)


def save_json(file_name, data):
    try:
        with open(file_name, 'w') as file:
            json.dump(data, file, indent=2)
    except Error:
        prnt(f"Error: Cannot write file: '{file_name}'")
        exit(1)


class KeyReader:

    def __init__(self):
        # Példányváltozó a lenyomott billentyű tárolására
        self.pressed_key = None

    def _on_press(self, key):
        """
        Billentyűlenyomás eseménykezelő.
        Elmenti az értéket a példányváltozóba és leállítja a listenert.
        """
        self.pressed_key = key
        # Leállítja a listenert az első lenyomás után
        return False

    def clear_stdin_buffer(self):
        """
        Megpróbálja kiüríteni a standard bemeneti puffert.
        Platformfüggetlen megközelítés, amely a platformspecifikus könyvtárakat használja.
        """
        if os.name == 'posix':
            # Linux/Unix/macOS (a "termios" és "select" modullal)
            try:
                import select
                import termios

                # Ellenőrizze, hogy van-e adat a stdin-ben 0 másodperc alatt
                while select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
                    # Olvassa ki az adatokat a pufferből (1 bájt/karakter)
                    sys.stdin.read(1)
            except (ImportError, OSError):
                # Nem interaktív terminál esetén (pl. futtatás fájlból), vagy ha termios nincs
                pass

        elif os.name == 'nt':
            # Windows
            try:
                import msvcrt
                # Kiüríti a billentyűzet puffert Windows alatt
                while msvcrt.kbhit():
                    msvcrt.getch()
            except ImportError:
                pass

    def read_key(self):
        """
        Blokkolva vár egy billentyűlenyomásra, és visszaadja azt.
        """
        # Reseteljük az előző értéket, ha a metódust többször hívjuk
        self.pressed_key = None

        # Elindítjuk a listenert. Az on_press metódus a saját példányunkhoz tartozik.
        with keyboard.Listener(on_press=self._on_press) as listener:
            listener.join()

        self.clear_stdin_buffer()

        return self.pressed_key

