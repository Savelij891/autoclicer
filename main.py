import threading
import time
from tkinter import Tk, Label, Button, Entry, StringVar, messagebox
from pynput.mouse import Button as MouseButton, Controller
from pynput.keyboard import Listener, Key, KeyCode

# --- Глобальные переменные ---
mouse = Controller()
click_thread = None
running = False
program_active = True

# Переводы (2025)
LANGUAGES = {
    'RU': {
        'title': 'Автокликер 2025',
        'status': 'Статус: ',
        'off': 'ВЫКЛ',
        'on': 'ВКЛ',
        'hotkey': 'Клавиша старта:',
        'save': 'Сохранить',
        'lang': 'English',
        'guide': 'F6 (по умолчанию) - запуск/стоп'
    },
    'EN': {
        'title': 'Autoclicker 2025',
        'status': 'Status: ',
        'off': 'OFF',
        'on': 'ON',
        'hotkey': 'Start key:',
        'save': 'Save',
        'lang': 'Русский',
        'guide': 'F6 (default) - start/stop'
    }
}

class AutoClicker(threading.Thread):
    def __init__(self, delay):
        super().__init__()
        self.delay = delay
        self.clicking = False
        self.active = True

    def run(self):
        while self.active:
            if self.clicking:
                mouse.click(MouseButton.left)
            time.sleep(self.delay)

# --- Настройки по умолчанию ---
current_lang = 'RU'
start_stop_key = Key.f6

def toggle_clicking():
    global running
    running = not running
    click_thread.clicking = running
    update_ui_status()

def on_press(key):
    # Проверка нажатия горячей клавиши
    if key == start_stop_key:
        toggle_clicking()

# --- GUI функции ---
def update_ui_status():
    status_text = LANGUAGES[current_lang]['on'] if running else LANGUAGES[current_lang]['off']
    color = "green" if running else "red"
    status_label.config(text=f"{LANGUAGES[current_lang]['status']} {status_text}", fg=color)

def switch_language():
    global current_lang
    current_lang = 'EN' if current_lang == 'RU' else 'RU'
    root.title(LANGUAGES[current_lang]['title'])
    hotkey_label.config(text=LANGUAGES[current_lang]['hotkey'])
    lang_btn.config(text=LANGUAGES[current_lang]['lang'])
    save_btn.config(text=LANGUAGES[current_lang]['save'])
    guide_label.config(text=LANGUAGES[current_lang]['guide'])
    update_ui_status()

def change_hotkey():
    global start_stop_key
    new_key = key_entry.get().lower()
    if len(new_key) == 1:
        start_stop_key = KeyCode(char=new_key)
    elif new_key.startswith('f') and new_key[1:].isdigit():
        f_num = int(new_key[1:])
        start_stop_key = getattr(Key, f'f{f_num}', Key.f6)
    else:
        messagebox.showwarning("Error", "Use single char or F1-F12")

# --- Основное окно ---
root = Tk()
root.title(LANGUAGES[current_lang]['title'])
root.geometry("300x250")
root.resizable(False, False)

status_label = Label(root, font=("Arial", 14))
status_label.pack(pady=10)

hotkey_label = Label(root, text=LANGUAGES[current_lang]['hotkey'])
hotkey_label.pack()

key_entry = Entry(root, justify='center')
key_entry.insert(0, "f6")
key_entry.pack(pady=5)

save_btn = Button(root, text=LANGUAGES[current_lang]['save'], command=change_hotkey)
save_btn.pack(pady=5)

lang_btn = Button(root, text=LANGUAGES[current_lang]['lang'], command=switch_language)
lang_btn.pack(pady=10)

guide_label = Label(root, text=LANGUAGES[current_lang]['guide'], font=("Arial", 8))
guide_label.pack(side="bottom")

update_ui_status()

# Запуск потоков
click_thread = AutoClicker(0.01) # Задержка между кликами (0.01 сек)
click_thread.start()

listener = Listener(on_press=on_press)
listener.start()

def on_closing():
    click_thread.active = False
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
