"""Provide a widget for a status bar.

Copyright (c) 2025-2026 Peter Triesberger
For further information see https://github.com/peter88213/nv_writer
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
from nvwriter.nvwriter_globals import prefs
from nvwriter.writer_locale import _
import tkinter as tk


class StatusBar(tk.Frame):

    def __init__(self, parent, model, **kw):
        super().__init__(
            parent,
            **kw,
        )
        self._mdl = model

        self._lockModificationIndicator = False

        # Word count.
        self._wordCount = tk.Label(
            self,
            text='',
            anchor='w',
            padx=5,
            pady=2,
        )
        self._wordCount.pack(
            side='right',
        )

        # Modification indicator.
        self._modificationIndicator = tk.Label(
            self,
            text='',
            anchor='w',
            padx=5,
            pady=2,
        )
        self._modificationIndicator.pack(
            side='right',
        )

        # Navigational breadcrumbs: Book | Chapter | Section.
        self._breadcrumbs = tk.Label(
            self,
            text='',
            anchor='w',
            padx=5,
            pady=2,
        )
        self._breadcrumbs.pack(
            side='left',
        )

    def highlight(self):
        self.configure(background=prefs['color_status_bg'])
        self._breadcrumbs.configure(
            foreground=prefs['color_status_fg'],
            background=prefs['color_status_bg'],
        )
        self._modificationIndicator.configure(
            foreground=prefs['color_status_fg'],
            background=prefs['color_status_bg'],
        )
        self._wordCount.configure(
            foreground=prefs['color_status_fg'],
            background=prefs['color_status_bg'],
        )

    def normal(self):
        self.configure(background=prefs['color_bg'])
        self._breadcrumbs.configure(
            foreground=prefs['color_strong'],
            background=prefs['color_bg'],
        )
        self._modificationIndicator.configure(
            foreground=prefs['color_strong'],
            background=prefs['color_bg'],
        )
        self._wordCount.configure(
            foreground=prefs['color_strong'],
            background=prefs['color_bg'],
        )

    def set_breadcrumbs(self, book, chapter, section):

        def shorten(text, length):
            if len(text) > length:
                return f'{text[:length - 3]}[…]'

            return text

        lengthTotal = 80
        lengthEntry = 25
        book = book or _('Untitled')
        book = shorten(book, lengthEntry)
        lengthTotal -= len(book)
        lengthEntry = lengthTotal // 2
        chapter = chapter or _('Untitled')
        chapter = shorten(chapter, lengthEntry)
        section = section or _('Untitled')
        self._breadcrumbs.configure(
            text=(f'{book} | {chapter} | {section}')
        )

    def set_status_cloned(self):
        self._modificationIndicator.configure(text=f"[{_('Cloned')}]")
        self._lockModificationIndicator = False

    def set_font(self, fontSize):
        size = int(fontSize * 0.8)
        font = (prefs['font_name'], size)
        self._breadcrumbs.configure(font=font)
        self._modificationIndicator.configure(font=font)
        self._wordCount.configure(font=font)

    def set_status_modified(self, isModified):
        if isModified:
            self._modificationIndicator.configure(text=f"[{_('Modified')}]")
            self._lockModificationIndicator = False
        elif not self._lockModificationIndicator:
            self._modificationIndicator.configure(text='')

    def set_status_saved(self):
        self._modificationIndicator.configure(text=f"[{_('Saved')}]")
        self._lockModificationIndicator = True

    def set_wordcount(self, wcText):
        self._wordCount.configure(text=wcText)

