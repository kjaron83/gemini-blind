import json
from pynput import keyboard

def load_json(file_name):
    try:
        with open(file_name, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: The file '{file_name}' was not found.")
        exit(1)


def save_json(file_name, data):
    try:
        with open(file_name, 'w') as file:
            json.dump(data, file)
    except Error:
        print(f"Error: Cannot write file: '{file_name}'")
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

    def read_key(self):
        """
        Blokkolva vár egy billentyűlenyomásra, és visszaadja azt.
        """
        # Reseteljük az előző értéket, ha a metódust többször hívjuk
        self.pressed_key = None

        # Elindítjuk a listenert. Az on_press metódus a saját példányunkhoz tartozik.
        with keyboard.Listener(on_press=self._on_press) as listener:
            listener.join()

        return self.pressed_key

