import threading
from tkinter import *
from tkinter import ttk, filedialog

from yt_dlp import YoutubeDL


class Downloader:
    def __init__(self, rt: Tk):
        self.rt = rt
        self.url = StringVar()
        self.path = StringVar()
        self.progress_bar = None
        self.qualities = ['144p', '240', '360p', '480', '720p', '1080p']
        self.quality = StringVar()
        self.setup_ui()

    def select_directory(self):
        self.path.set(filedialog.askdirectory())

    def _download_thread(self, quality: str = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best') -> None:
        opts = {
            'format': quality,
            'outtmpl': f'{self.path.get()}/%(title)s.%(ext)s',
            'quiet': True,
            'remote_components': {'ejs:github'},
            'progress_hooks': [self.hook]
        }

        with YoutubeDL(opts) as ydl:
            ydl.download([self.url.get()])

    def download(self) -> None:
        self.progress_bar['value'] = 0

        quality = self._map_quality(self.quality.get())
        thread = threading.Thread(target=self._download_thread, args=[quality])
        thread.daemon = True
        thread.start()

    @staticmethod
    def get_info(url: str) -> dict:
        opts = {
            'quiet': True,
            'no_warnings': True,
            'remote_components': {'ejs:github'},
        }

        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title'),
                'duration': info.get('duration'),
                'uploader': info.get('uploader'),
            }

    def setup_ui(self):
        self.rt.title('Video Downloader')
        self.rt.geometry('500x250')
        mainframe = ttk.Frame(self.rt, padding=(30, 40, 30, 40))
        mainframe.grid(column=0, row=0, sticky=(N, W, E, S))

        ttk.Label(mainframe, text='Введите URL видео').grid(column=3, row=1, sticky=W)
        ttk.Entry(mainframe, width=15, textvariable=self.url).grid(column=2, row=1, sticky=(W, E))
        ttk.Button(mainframe, text='Выбрать папку', command=self.select_directory).grid(column=3, row=2, sticky=W)
        ttk.Entry(mainframe, textvariable=self.path).grid(column=2, row=2, sticky=(W, E))

        self.quality.set('144p')
        OptionMenu(mainframe, self.quality, *self.qualities).grid(column=1, row=3, sticky=W)
        ttk.Button(mainframe, text='Скачать видео', command=self.download).grid(column=2, row=3, sticky=W)
        self.progress_bar = ttk.Progressbar(mainframe, orient='horizontal', maximum=100)
        self.progress_bar.grid(column=2, row=4, sticky=(W, E))

        self.rt.columnconfigure(0, weight=1)
        self.rt.rowconfigure(0, weight=1)
        mainframe.columnconfigure(2, weight=1)
        for child in mainframe.winfo_children():
            child.grid_configure(padx=5, pady=5)

    def hook(self, callback):
        if callback['status'] == 'downloading':
            percent = callback['_percent']
            self.rt.after(0, self._update_progress, percent)
        elif callback['status'] == 'finished':
            self.rt.after(0, self._download_finished)

    def _update_progress(self, percent: float):
        self.progress_bar['value'] = percent

    def _download_finished(self):
        self.progress_bar['value'] = 100.0

    @staticmethod
    def _map_quality(q: str) -> str:
        mapping = {
            '144p': 'bestvideo[ext=mp4][height<=144]+bestaudio[ext=m4a]/best[ext=mp4]',
            '240p': 'bestvideo[ext=mp4][height<=240]+bestaudio[ext=m4a]/best[ext=mp4]',
            '360p': 'bestvideo[ext=mp4][height<=360]+bestaudio[ext=m4a]/best[ext=mp4]',
            '480p': 'bestvideo[ext=mp4][height<=480]+bestaudio[ext=m4a]/best[ext=mp4]',
            '720p': 'bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/best[ext=mp4]',
            '1080p': 'bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4]',
        }
        return mapping.get(q)


root = Tk()
downloader = Downloader(root)
root.mainloop()
