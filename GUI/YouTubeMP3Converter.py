from tkinter import *
from tkinter import ttk, filedialog
from tkinter import messagebox
import os

class YouTubeMP3Downloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube MP3 Downloader")
        self.root.geometry("800x500")
        self.root.configure(bg='#f0f0f0')

        # Стилизация
        self.style = ttk.Style()
        self.style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10))
        self.style.configure('TEntry', font=('Arial', 10))
        self.style.configure('TCombobox', font=('Arial', 10))

        self.setup_ui()

    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=BOTH, expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame, text="YouTube MP3 Downloader",
                                font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 30))

        # Секция для скачивания YouTube аудио
        download_frame = ttk.LabelFrame(main_frame, text="Скачать аудио с YouTube", padding="15")
        download_frame.pack(fill=X, pady=(0, 20))

        ttk.Label(download_frame, text="Вставьте ссылку на видео:").pack(anchor=NW)

        self.url_entry = ttk.Entry(download_frame, width=60)
        self.url_entry.pack(anchor=NW, padx=8, pady=8, fill=X)

        # Фрейм для выбора качества аудио
        quality_frame = ttk.Frame(download_frame)
        quality_frame.pack(fill=X, pady=(10, 0))

        ttk.Label(quality_frame, text="Качество аудио:").pack(side=LEFT)

        # Выбор качества аудио
        self.quality_var = StringVar(value="192 kbps")
        qualities = ["128 kbps", "192 kbps", "256 kbps", "320 kbps"]

        self.quality_combo = ttk.Combobox(
            quality_frame,
            textvariable=self.quality_var,
            values=qualities,
            state="readonly",
            width=15
        )
        self.quality_combo.pack(side=LEFT, padx=(10, 0))

        # Фрейм для выбора папки назначения
        folder_frame = ttk.Frame(download_frame)
        folder_frame.pack(fill=X, pady=(10, 0))

        ttk.Label(folder_frame, text="Папка для сохранения:").pack(anchor=NW)

        # Фрейм для поля пути и кнопки обзора
        path_frame = ttk.Frame(folder_frame)
        path_frame.pack(fill=X, pady=8)

        self.folder_path_entry = ttk.Entry(path_frame)
        self.folder_path_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))

        # Устанавливаем папку загрузок по умолчанию
        default_downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        self.folder_path_entry.insert(0, default_downloads)

        browse_button = ttk.Button(path_frame, text="Обзор...",
                                   command=self.browse_folder)
        browse_button.pack(side=RIGHT)

        download_button = ttk.Button(download_frame, text="Скачать MP3",
                                     command=self.download_audio)
        download_button.pack(anchor=NE, pady=(10, 0))

        # Секция статуса
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=X, pady=(20, 0))

        self.status_label = ttk.Label(status_frame, text="Готов к работе",
                                      foreground="green")
        self.status_label.pack(anchor=W)

        # Прогресс бар
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=X, pady=(10, 0))

    def browse_folder(self):
        """Открыть диалог выбора папки"""
        folder_selected = filedialog.askdirectory(
            title="Выберите папку для сохранения"
        )

        if folder_selected:
            self.folder_path_entry.delete(0, END)
            self.folder_path_entry.insert(0, folder_selected)
            self.update_status("Папка выбрана: " + folder_selected)

    def download_audio(self):
        """Функция для скачивания аудио с исправлением SSL"""
        import yt_dlp
        import certifi
        import ssl

        url = self.url_entry.get().strip()
        save_path = self.folder_path_entry.get().strip()

        if not url:
            messagebox.showerror("Ошибка", "Пожалуйста, введите ссылку на видео")
            return

        if not save_path:
            messagebox.showerror("Ошибка", "Пожалуйста, выберите папку для сохранения")
            return

        try:
            self.update_status("Подключаемся к YouTube...")
            self.progress.start()

            # Устанавливаем путь к сертификатам
            ssl_context = ssl.create_default_context(cafile=certifi.where())

            quality_map = {
                "128 kbps": "128",
                "192 kbps": "192",
                "256 kbps": "256",
                "320 kbps": "320"
            }

            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': quality_map[self.quality_var.get()],
                }],
                'outtmpl': os.path.join(save_path, '%(title)s.%(ext)s'),
                'quiet': True,
                'no_warnings': False,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.update_status("Скачиваем аудио...")
                ydl.download([url])

            self.progress.stop()
            self.update_status("Скачивание завершено!", "green")
            messagebox.showinfo("Успех", "Аудио успешно скачано!")

        except Exception as e:
            self.progress.stop()
            messagebox.showerror("Ошибка", f"Произошла ошибка при скачивании: {str(e)}")
            self.update_status("Ошибка при скачивании", "red")

    def is_valid_youtube_url(self, url):
        """Проверка валидности YouTube ссылки"""
        youtube_domains = [
            'youtube.com',
            'www.youtube.com',
            'm.youtube.com',
            'youtu.be',
            'www.youtu.be'
        ]
        return any(domain in url for domain in youtube_domains)

    def download_complete(self, file_path, quality):
        """Завершение скачивания"""
        self.progress.stop()
        filename = os.path.basename(file_path)
        self.update_status(f"Скачивание аудио ({quality}) завершено!", "green")
        messagebox.showinfo("Успех",
                            f"Аудио успешно скачано!\n"
                            f"Качество: {quality}\n"
                            f"Файл: {filename}\n"
                            f"Папка: {os.path.dirname(file_path)}")

    def update_status(self, message, color="black"):
        """Обновление статуса"""
        self.status_label.config(text=message, foreground=color)


# Создание и запуск приложения
if __name__ == "__main__":
    root = Tk()
    app = YouTubeMP3Downloader(root)
    root.mainloop()
