import os
import random
import base64
import io
import threading
from socket import socket, AF_INET, SOCK_STREAM

from customtkinter import *
from tkinter import filedialog
from PIL import Image

ScalingTracker.deactivate_automatic_dpi_awareness = True

class MainWindow(CTk):
    def __init__(self):
        super().__init__()

        self.geometry("600x450")
        self.title("LogiTalk")

        self.username = "Anastasia"
        self.profile_image = None
        self.profile_ctk_image = None
        self.message_images = []

        self.sock = None

        # =========================
        # ТЕМИ
        # =========================

        self.themes = {
            "Чорна": {
                "mode": "dark",
                "bg": "#181818",
                "frame": "#252525",
                "message": "#353535",
                "text": "white",
                "button": "#444444"
            },

            "Біла": {
                "mode": "light",
                "bg": "#F2F2F2",
                "frame": "#FFFFFF",
                "message": "#DDDDDD",
                "text": "#111111",
                "button": "#CCCCCC"
            },

            "Темно-синя": {
                "mode": "dark",
                "bg": "#101B30",
                "frame": "#172943",
                "message": "#243B5A",
                "text": "white",
                "button": "#31547D"
            }
        }

        self.current_theme = "Чорна"
        self.is_show_menu = False

        # =========================
        # БОКОВЕ МЕНЮ
        # =========================

        self.menu_frame = CTkFrame(
            self,
            width=40
        )

        self.menu_frame.place(x=0, y=0)
        self.menu_frame.pack_propagate(False)

        self.menu_button = CTkButton(
            self,
            text="▶",
            width=40,
            command=self.toggle_menu
        )

        self.menu_button.place(x=0, y=0)

        # =========================
        # ПОЛЕ ЧАТУ
        # =========================

        self.chat_field = CTkScrollableFrame(self)

        # =========================
        # ПОЛЕ ВВЕДЕННЯ
        # =========================

        self.message_entry = CTkEntry(
            self,
            placeholder_text="Введіть повідомлення:",
            height=40
        )

        # Відправка повідомлення через Enter
        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message() or "break"
        )

        self.send_button = CTkButton(
            self,
            text="➤",
            width=45,
            height=40,
            command=self.send_message
        )

        self.image_button = CTkButton(
            self,
            text="📂",
            width=45,
            height=40,
            command=self.open_image
        )

        # =========================
        # ІНТЕРФЕЙС
        # =========================

        self.apply_theme()
        self.adaptive_ui()

        # =========================
        # ПІДКЛЮЧЕННЯ ДО СЕРВЕРА
        # =========================

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)

            self.sock.connect(
                ("localhost", 8080)
            )

            hello = (
                f"TEXT@{self.username}@"
                f"[SYSTEM] {self.username} приєднався до чату!\n"
            )

            self.sock.sendall(
                hello.encode("utf-8")
            )

            threading.Thread(
                target=self.recv_message,
                daemon=True
            ).start()

        except Exception as e:
            self.sock = None

            self.add_message(
                f"Помилка підключення до сервера: {e}"
            )

    # =====================================
    # БОКОВЕ МЕНЮ
    # =====================================

    def toggle_menu(self):

        if self.is_show_menu:
            self.is_show_menu = False

            self.menu_button.configure(
                text="▶"
            )

            for widget in self.menu_frame.winfo_children():
                widget.destroy()

        else:
            self.is_show_menu = True

            self.menu_button.configure(
                text="◀"
            )

            self.create_menu()

        self.adaptive_ui()

    def create_menu(self):

        theme = self.themes[self.current_theme]

        CTkLabel(
            self.menu_frame,
            text="МІЙ ПРОФІЛЬ",
            font=("Arial", 18, "bold"),
            text_color=theme["text"]
        ).pack(pady=15)

        # ФОТО ПРОФІЛЮ

        if self.profile_ctk_image:

            self.avatar_label = CTkLabel(
                self.menu_frame,
                text="",
                image=self.profile_ctk_image
            )

        else:

            self.avatar_label = CTkLabel(
                self.menu_frame,
                text="👤",
                font=("Arial", 45)
            )

        self.avatar_label.pack(pady=5)

        CTkButton(
            self.menu_frame,
            text="Змінити фотографію",
            command=self.change_photo
        ).pack(pady=5, padx=10)

        # НІКНЕЙМ

        CTkLabel(
            self.menu_frame,
            text="Ваш нікнейм:",
            text_color=theme["text"]
        ).pack(pady=(15, 5))

        self.name_entry = CTkEntry(
            self.menu_frame,
            placeholder_text="Введіть нік..."
        )

        self.name_entry.insert(
            0,
            self.username
        )

        self.name_entry.pack(padx=10)

        CTkButton(
            self.menu_frame,
            text="Зберегти нік",
            command=self.save_name
        ).pack(pady=10, padx=10)

        # ВИБІР ТЕМИ

        CTkLabel(
            self.menu_frame,
            text="ТЕМА ЧАТУ",
            font=("Arial", 15, "bold"),
            text_color=theme["text"]
        ).pack(pady=(15, 5))

        self.theme_menu = CTkOptionMenu(
            self.menu_frame,
            values=[
                "Чорна",
                "Біла",
                "Темно-синя"
            ],
            command=self.change_theme
        )

        self.theme_menu.pack(
            padx=10,
            pady=5
        )

        self.theme_menu.set(
            self.current_theme
        )

        # ПОЛІТИКА КОНФІДЕНЦІЙНОСТІ

        CTkButton(
            self.menu_frame,
            text="🔒 Політика конфіденційності",
            command=self.show_privacy_policy
        ).pack(
            pady=15,
            padx=5
        )

    # =====================================
    # ЗМІНА ФОТОГРАФІЇ
    # =====================================

    def change_photo(self):

        file_name = filedialog.askopenfilename(
            filetypes=[
                ("Зображення", "*.png *.jpg *.jpeg *.jfif")
            ]
        )

        if not file_name:
            return

        try:

            image = Image.open(
                file_name
            ).convert("RGB")

            image.thumbnail((100, 100))

            self.profile_image = image.copy()

            self.profile_ctk_image = CTkImage(
                light_image=image,
                dark_image=image,
                size=(100, 100)
            )

            self.avatar_label.configure(
                image=self.profile_ctk_image,
                text=""
            )

            self.add_message(
                "Фотографію профілю змінено!"
            )

        except Exception as e:

            self.add_message(
                f"Помилка фотографії: {e}"
            )

    # =====================================
    # ЗМІНА НІКНЕЙМУ
    # =====================================

    def save_name(self):

        new_name = self.name_entry.get().strip()

        if not new_name:

            self.add_message(
                "Нікнейм не може бути порожнім!"
            )

            return

        old_name = self.username

        self.username = new_name

        self.add_message(
            f"Ви змінили нікнейм: {old_name} → {new_name}"
        )

    # =====================================
    # ЗМІНА ТЕМИ
    # =====================================

    def change_theme(self, theme_name):

        self.current_theme = theme_name

        self.apply_theme()

        # Оновлення оформлення меню
        if self.is_show_menu:
            for widget in self.menu_frame.winfo_children():
                try:
                    if isinstance(widget, CTkLabel):
                        widget.configure(
                            text_color=self.themes[theme_name]["text"]
                        )
                except Exception:
                    pass

    def apply_theme(self):

        theme = self.themes[self.current_theme]

        set_appearance_mode(
            theme["mode"]
        )

        self.configure(
            fg_color=theme["bg"]
        )

        self.menu_frame.configure(
            fg_color=theme["frame"]
        )

        self.chat_field.configure(
            fg_color=theme["bg"]
        )

        self.message_entry.configure(
            fg_color=theme["frame"],
            text_color=theme["text"],
            border_color=theme["button"]
        )

        self.send_button.configure(
            fg_color=theme["button"],
            text_color=theme["text"]
        )

        self.image_button.configure(
            fg_color=theme["button"],
            text_color=theme["text"]
        )

        self.menu_button.configure(
            fg_color=theme["button"],
            text_color=theme["text"]
        )

        # Оновлення старих повідомлень

        for widget in self.chat_field.winfo_children():

            try:

                widget.configure(
                    fg_color=theme["message"]
                )

                for child in widget.winfo_children():

                    child.configure(
                        text_color=theme["text"]
                    )

            except Exception:
                pass

    # =====================================
    # ПОЛІТИКА КОНФІДЕНЦІЙНОСТІ
    # =====================================

    def show_privacy_policy(self):

        window = CTkToplevel(self)

        window.geometry("520x600")
        window.title("Політика конфіденційності")
        window.resizable(False, False)
        window.transient(self)

        theme = self.themes[self.current_theme]

        window.configure(
            fg_color=theme["bg"]
        )

        CTkLabel(
            window,
            text="🔐 ПОЛІТИКА КОНФІДЕНЦІЙНОСТІ",
            font=("Arial", 19, "bold"),
            text_color=theme["text"]
        ).pack(pady=15)

        policy_text = """
LOGITALK — ПОЛІТИКА КОНФІДЕНЦІЙНОСТІ

Версія 1.0 | Офіційно, але без зайвої драми 🗿

━━━━━━━━━━━━━━━━━━━━

1. ОСОБИСТА ІНФОРМАЦІЯ 👤

Для роботи чату використовуються:

• Ваш нікнейм.
• Фотографія профілю.
• Текстові повідомлення.
• Надіслані зображення.

Не передавайте в чат паролі, адреси,
номери документів та інші конфіденційні дані.

2. ПОВІДОМЛЕННЯ ТА МЕДІА 📩

Повідомлення та фотографії передаються
через сервер чату.

Їх можуть отримувати інші учасники
відповідного чату.

Пам'ятайте: кнопка «Видалити» не завжди
означає, що копії вже зникли.
Скриншоти ніхто не скасовував 💀

3. ЗАХИСТ ІНФОРМАЦІЇ 🛡️

Звичайне TCP-з'єднання саме по собі
не забезпечує шифрування повідомлень.

Адміністратор сервера може мати технічний
доступ до переданих через нього даних.

4. ПРОФІЛЬ ⚙️

Ви можете змінювати нікнейм,
фотографію та тему оформлення.

Зміна зовнішнього вигляду профілю
не означає автоматичного видалення
інформації із сервера.

5. ПЕРЕДАЧА ДАНИХ 🌐

Дані передаються серверу для забезпечення
роботи чату та доставки повідомлень.

Не використовуйте чат для передачі
інформації, яку не можна розголошувати.

6. ВАШІ ПРАВА 📜

Ви можете припинити користуватися чатом.

Питання щодо збереження та видалення
даних потрібно адресувати адміністратору
сервера.
"""

        textbox = CTkTextbox(
            window,
            width=470,
            height=460,
            wrap="word",
            font=("Arial", 13)
        )

        textbox.pack(
            padx=20,
            pady=10
        )

        textbox.insert(
            "1.0",
            policy_text
        )

        textbox.configure(
            state="disabled"
        )

        CTkButton(
            window,
            text="Я все зрозумів 🗿",
            command=window.destroy
        ).pack(pady=10)

    # =====================================
    # АДАПТИВНИЙ ІНТЕРФЕЙС
    # =====================================

    def adaptive_ui(self):

        width = self.winfo_width()
        height = self.winfo_height()

        if width <= 1 or height <= 1:
            self.after(100, self.adaptive_ui)
            return

        menu_width = 200 if self.is_show_menu else 40

        # Боковое меню
        self.menu_frame.configure(
            width=menu_width,
            height=height
        )

        self.menu_frame.place(
            x=0,
            y=0
        )

        self.menu_button.place(
            x=0,
            y=0
        )

        # Поле сообщений
        chat_width = width - menu_width
        chat_height = height - 55

        self.chat_field.configure(
            width=chat_width,
            height=chat_height
        )

        self.chat_field.place(
            x=menu_width,
            y=0
        )

        # Нижняя панель
        input_y = height - 45

        # Кнопка отправки
        self.send_button.place(
            x=width - 50,
            y=input_y
        )

        # Кнопка изображения
        self.image_button.place(
            x=width - 100,
            y=input_y
        )

        # Поле написания сообщения
        entry_width = width - menu_width - 155

        self.message_entry.configure(
            width=max(50, entry_width)
        )

        self.message_entry.place(
            x=menu_width + 5,
            y=input_y
        )

        self.after(100, self.adaptive_ui)

    # =====================================
    # ДОДАВАННЯ ПОВІДОМЛЕНЬ
    # =====================================

    def add_message(self, message, img=None):

        theme = self.themes[self.current_theme]

        message_frame = CTkFrame(
            self.chat_field,
            fg_color=theme["message"]
        )

        message_frame.pack(
            pady=5,
            padx=5,
            anchor="w"
        )

        label = CTkLabel(
            message_frame,
            text=message,
            image=img,
            compound="top",
            wraplength=max(
                100,
                self.winfo_width() - 100
            ),
            text_color=theme["text"],
            justify="left"
        )

        label.pack(
            padx=10,
            pady=5
        )

        if img:
            self.message_images.append(img)

    # =====================================
    # ВІДПРАВКА ПОВІДОМЛЕНЬ
    # =====================================

    # Функція для надсилання повідомлення
    def send_message(self):
        # Отримуємо текст із поля введення та видаляємо зайві пробіли
        message = self.message_entry.get().strip()
        # Перевіряємо, чи не порожнє повідомлення
        if not message:
            return  # Якщо порожнє — завершуємо функцію
        # Відображаємо повідомлення в чаті разом із нікнеймом користувача
        self.add_message(
            f"{self.username}: {message}")
        # Перевіряємо, чи є підключення до сервера
        if self.sock:
            try:
                # Формуємо повідомлення для сервера
                # TEXT — тип повідомлення
                # @ — розділяє частини повідомлення
                # \n — позначає кінець повідомлення
                data = (
                    f"TEXT@{self.username}@{message}\n")
                # Перетворюємо текст у байти за допомогою UTF-8
                # та надсилаємо його через сокет на сервер
                self.sock.sendall(
                    data.encode("utf-8"))
            # Якщо під час надсилання виникла помилка
            except Exception as e:
                # Виводимо інформацію про помилку в чат
                self.add_message(f"Помилка надсилання: {e}")
        # Якщо підключення до сервера відсутнє
        else:
            # Повідомляємо користувача про відсутність з'єднання
            self.add_message("Немає підключення до сервера!")
        # Очищуємо поле введення після надсилання повідомлення
        self.message_entry.delete(0, END)

    def recv_message(self):

        buffer = ""

        while True:

            try:

                chunk = self.sock.recv(4096)

                if not chunk:
                    break

                buffer += chunk.decode(
                    "utf-8",
                    errors="ignore"
                )

                while "\n" in buffer:

                    line, buffer = buffer.split(
                        "\n",
                        1
                    )

                    self.after(
                        0,
                        self.handle_line,
                        line.strip()
                    )

            except Exception:
                break

        self.sock = None
    def get_join_message(self, username):

        messages = [
            f"🚀 {username} увірвався в чат!",
            f"👀 {username} тепер з нами!",
            f"🔥 {username} з'явився! Починається рух!",
            f"🎮 {username} приєднався до тусовки!",
            f"⚡ {username} телепортувався в чат!",
            f"🗿 {username} прибув. Усім зберігати спокій.",
            f"🌟 Вітаємо нового учасника — {username}!",
            f"🐸 {username} заскочив у чат!",
            f"💥 {username} тут! Чат більше не буде колишнім.",
            f"👑 На сервері новий бос — {username}!",
            f"🎉 {username} нарешті дістався до нас!",
            f"🦊 Увага! {username} з'явився на горизонті!",
            f"💫 {username} щойно приземлився в чат!",
            f"😎 {username} на зв'язку!"
        ]

        return random.choice(messages)

    def handle_line(self, line):

        if not line:
            return

        parts = line.split("@", 3)

        if parts[0] == "TEXT" and len(parts) >= 3:

            username = parts[1]
            message = parts[2]

            if message.startswith("[SYSTEM]"):

                self.add_message(
                    self.get_join_message(username)
                )

            else:

                self.add_message(
                    f"{username}: {message}"
                )

        elif parts[0] == "IMAGE" and len(parts) >= 4:

            try:

                img_data = base64.b64decode(
                    parts[3]
                )

                pil_img = Image.open(
                    io.BytesIO(img_data)
                )

                ctk_img = CTkImage(
                    light_image=pil_img,
                    dark_image=pil_img,
                    size=(250, 250)
                )

                self.add_message(
                    f"{parts[1]} надіслав(ла) зображення: {parts[2]}",
                    ctk_img
                )

            except Exception as e:

                self.add_message(
                    f"Помилка відображення: {e}"
                )

        else:

            self.add_message(line)
    # =====================================
    # НАДСИЛАННЯ ЗОБРАЖЕНЬ
    # =====================================

    def open_image(self):

        if not self.sock:

            self.add_message(
                "Немає підключення до сервера!"
            )

            return

        file_name = filedialog.askopenfilename(
            filetypes=[
                ("Зображення", "*.png *.jpg *.jpeg *.jfif")
            ]
        )

        if not file_name:
            return

        try:

            with open(file_name, "rb") as f:
                raw = f.read()

            b64_data = base64.b64encode(
                raw
            ).decode("ascii")

            short_name = os.path.basename(
                file_name
            )

            data = (
                f"IMAGE@{self.username}@"
                f"{short_name}@{b64_data}\n"
            )

            self.sock.sendall(
                data.encode("utf-8")
            )

            pil_img = Image.open(
                file_name
            )

            ctk_img = CTkImage(
                light_image=pil_img,
                dark_image=pil_img,
                size=(250, 250)
            )

            self.add_message(
                f"{self.username} надіслав(ла) зображення:",
                ctk_img
            )

        except Exception as e:

            self.add_message(
                f"Не вдалося надіслати зображення: {e}"
            )


# =====================================
# ЗАПУСК ПРОГРАМИ
# =====================================

if __name__ == "__main__":

    win = MainWindow()

    win.mainloop()
