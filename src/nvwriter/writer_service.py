"""Provide a service class for the distraction free editor mode.

Copyright (c) 2025-2026 Peter Triesberger
For further information see https://github.com/peter88213/nv_writer
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
import os
from pathlib import Path

from nvlib.controller.sub_controller import SubController
from nvlib.novx_globals import MANUSCRIPT_SUFFIX
from nvlib.novx_globals import PROOF_SUFFIX
from nvwriter.nvwriter_globals import DEFAULT_FONT
from nvwriter.nvwriter_globals import FEATURE
from nvwriter.nvwriter_globals import prefs
from nvwriter.scrollbar_styles import make_scrollbar_style
from nvwriter.writer_locale import _
from nvwriter.writer_view import WriterView
import tkinter as tk


class WriterService(SubController):
    INI_FILENAME = 'writer.ini'
    INI_FILEPATH = '.novx/config'
    SETTINGS = dict(
        username='',
        characters_per_line=80,
        color_ambient='#000000',
        color_bg='#262626',
        color_button_bg='#b3b3b3',
        color_button_fg='#262626',
        color_fg='#b3b3b3',
        color_em='#d9d9d9',
        color_notes='#ff0000',
        color_shortcut='#d9d9d9',
        color_status_bg='#b3b3b3',
        color_status_fg='#262626',
        color_strong='#d9d9d9',
        font_name=DEFAULT_FONT,
        padding_x=10,
        padding_y=10,
        resolution_index=1,
        line_height=1.2,
        para_spacing=0.5,
    )
    OPTIONS = dict(
        ask_for_confirmation=True,
        live_wordcount=False,
        show_footer_bar=True,
        show_help_screen=True,
    )

    def __init__(self, model, view, controller):
        self._mdl = model
        self._ui = view
        self._ctrl = controller

        #--- Load configuration.
        try:
            homeDir = str(Path.home()).replace('\\', '/')
            configDir = f'{homeDir}/{self.INI_FILEPATH}'
        except:
            configDir = '.'
        self.configuration = self._mdl.nvService.new_configuration(
            settings=self.SETTINGS,
            options=self.OPTIONS,
            filePath=f'{configDir}/{self.INI_FILENAME}',
        )
        self.configuration.read()
        prefs.update(self.configuration.settings)
        prefs.update(self.configuration.options)

        # Create the CustomScrollbarStyle object in tk.
        make_scrollbar_style()

    def on_quit(self):

        #--- Save configuration
        for keyword in prefs:
            if keyword in self.configuration.options:
                self.configuration.options[keyword] = prefs[keyword]
            elif keyword in self.configuration.settings:
                self.configuration.settings[keyword] = prefs[keyword]
        try:
            self.configuration.write()
        except PermissionError:
            # this might occur when the mode is toggled quickly via F11
            pass

    def start_editor(self):
        self._ui.restore_status()
        if self._ctrl.isLocked:
            return

        if not self._mdl.prjFile:
            return

        if not self._mdl.prjFile.filePath:
            return

        if not self._mdl.novel.sections:
            return

        activeDocuments = self._active_documents()
        if activeDocuments:
            activeDocuments.insert(
                0,
                f"{_('Documents found that might be edited')}:"
            )
            self._ui.show_error(
                message=_('Editing not possible'),
                detail='\n- '.join(activeDocuments),
                title=FEATURE,
            )
            return

        writerWindow = tk.Toplevel(None)
        writerWindow.grab_set()
        writerWindow.attributes('-fullscreen', True)
        self.writer = WriterView(
            writerWindow,
            self._mdl,
            self._ui,
            self._ctrl,
        )

    def _active_documents(self):
        docTypes = {
            _('Editable manuscript'): f'{MANUSCRIPT_SUFFIX}.odt',
            _('Tagged manuscript for proofing'): f'{PROOF_SUFFIX}.odt',
        }
        activeDocs = []
        try:
            fileName, __ = os.path.splitext(self._mdl.prjFile.filePath)
        except TypeError:
            pass
        else:
            for doc in docTypes:
                if os.path.isfile(f'{fileName}{docTypes[doc]}'):
                    activeDocs.append(doc)
        return activeDocs

