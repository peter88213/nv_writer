"""Provide a widget for a collapsible dialog bar.

Copyright (c) 2026 Peter Triesberger
For further information see https://github.com/peter88213/nv_writer
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
from nvwriter.nvwriter_globals import prefs
from nvwriter.platform.platform_settings import KEYS
from nvwriter.writer_locale import _
import tkinter as tk
from tkinter import messagebox


class TextModeDialogs(tk.Frame):

    def __init__(self, parent, **kw):

        super().__init__(parent, background=prefs['color_bg'], **kw,)
        self._entries = []
        messageLabel = tk.Label(
            self,
            background=prefs['color_bg'],
            foreground=prefs['color_shortcut'],
        )
        self._entries.append(messageLabel)

    def set_font(self, fontSize):
        size = int(fontSize * 0.8)
        font = (prefs['font_name'], size)
        for entry in self._entries:
            entry.configure(font=font)

    def ask_yes_no(self, message, **options):
        return messagebox.askyesno(
            message=message,
            **options
        )

    def ask_yes_no_cancel(self, message, **options):
        return messagebox.askyesnocancel(
            message=message,
            **options
        )

