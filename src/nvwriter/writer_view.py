"""Provide a modal window class for distraction free writing.

Copyright (c) 2025-2026 Peter Triesberger
For further information see https://github.com/peter88213/nv_writer
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
from tkinter import font as tkFont
from tkinter import ttk

from nvwriter.editor_box import EditorBox
from nvwriter.footer_bar import FooterBar
from nvwriter.help_screen import HelpScreen
from nvwriter.nvwriter_globals import DEFAULT_HEIGHT
from nvwriter.nvwriter_globals import MAX_CH_PER_LINE
from nvwriter.nvwriter_globals import MIN_FONT_SIZE
from nvwriter.nvwriter_globals import RESOLUTIONS
from nvwriter.nvwriter_globals import SCROLLBAR_WIDTH
from nvwriter.nvwriter_globals import check_editor_settings
from nvwriter.nvwriter_globals import prefs
from nvwriter.platform.platform_settings import PLATFORM
from nvwriter.status_bar import StatusBar
from nvwriter.writer_ctrl import WriterCtrl


class WriterView(WriterCtrl):

    def __init__(
        self,
        master,
        model,
        view,
        controller,
    ):
        self._root = master
        self._mdl = model
        self._ui = view
        self._ctrl = controller
        self._focus_app_window(False)

        self._root.config(bg=prefs['color_ambient'])

        self._section = None
        self._scId = None
        self.wordCounter = self._mdl.nvService.get_word_counter()
        self._initialWc = 0
        self._actualWordCount = None

        check_editor_settings(self._root)

        #--- Calculate the font sizes for various scales.

        def get_x_sizes(height, width, fontSize):
            scale = height / DEFAULT_HEIGHT
            paddingX = round(int(prefs['padding_x']) * scale)
            textAreaWidth = width - (2 * paddingX) - SCROLLBAR_WIDTH
            font = tkFont.Font(family=prefs['font_name'], size=fontSize)
            lineLength = font.measure('0') * MAX_CH_PER_LINE
            return lineLength, textAreaWidth

        self._fontSizes = []
        fontSize = MIN_FONT_SIZE
        for height, width in RESOLUTIONS:
            lineLength, textAreaWidth = get_x_sizes(height, width, fontSize)
            while lineLength < textAreaWidth:
                fontSize += 1
                lineLength, textAreaWidth = get_x_sizes(height, width, fontSize)
            self._fontSizes.append(fontSize - 1)

        #--- Set the workspace.
        resolutionIndex = int(prefs['resolution_index'])
        height, width = RESOLUTIONS[resolutionIndex]
        scale = height / DEFAULT_HEIGHT
        self._editorWindow = ttk.Frame(
            self._root,
            height=height,
            width=width,
        )
        self._editorWindow.pack(expand=True,)
        self._editorWindow.pack_propagate(0)
        self._editorWindow.focus()

        paddingX = round(int(prefs['padding_x']) * scale)
        fontSize = self._fontSizes[resolutionIndex]

        #--- Add a status bar to the editor window.
        self._statusBar = StatusBar(self._editorWindow, self._mdl)
        self._statusBar.set_font(fontSize)
        self._statusBar.pack(fill='x')

        #--- Add a help window to the editor window.
        self._helpScreen = HelpScreen(self._editorWindow)
        self._helpScreen.set_font(fontSize, scale)

        #--- Add a text editor with scrollbar to the editor window.

        # Update the scrollbar color.
        # (CustomScrollbarStyle is created once in WriterService)
        ttk.Style().configure(
            'CustomScrollbarStyle.Vertical.TScrollbar',
            troughcolor=prefs['color_bg'],
            background=prefs['color_bg'],
        )
        lineSpacing, paragraphSpacing = self._get_spacing()
        self._textEditor = EditorBox(
            self._editorWindow,
            vstyle='CustomScrollbarStyle.Vertical.TScrollbar',
            username=prefs['username'] or self._mdl.novel.authorName,
            wrap='word',
            undo=True,
            maxundo=-1,
            autoseparators=True,
            fg=prefs['color_fg'],
            bg=prefs['color_bg'],
            insertbackground=prefs['color_fg'],
            spacing2=round(lineSpacing * scale),
            spacing3=round(paragraphSpacing * scale),
            padx=paddingX,
            pady=round(int(prefs['padding_y']) * scale),
            width=prefs['characters_per_line'],
            font=(prefs['font_name'], fontSize),
        )
        self._textEditor.pack(fill='both', expand=True)

        #--- Add a footer bar to the editor window.
        self._footerBar = FooterBar(self._editorWindow)
        self._footerBar.set_font(fontSize)

        #--- Restore the previous session's layout.
        if prefs['show_footer_bar']:
            self._show_footer_bar()
            self._statusBar.highlight()
        else:
            self._statusBar.normal()
        if prefs['show_help_screen']:
            self._show_help_screen()

        #--- Bind events.
        self._bind_events()

        #--- Configure the editor.
        self._set_wc_mode()
        self._initialize_editor()

    def _decrease_screen_size(self, event=False):
        resolutionIndex = int(prefs['resolution_index'])
        if resolutionIndex > 0:
            resolutionIndex -= 1
            prefs['resolution_index'] = resolutionIndex
            self._reconfigure_screen()

    def _focus_app_window(self, giveFocus):
        if giveFocus:
            if PLATFORM == 'win':
                self._ui.root.deiconify()
            self._ui.root.lift()
        else:
            if PLATFORM == 'win':
                self._ui.root.iconify()

    def _get_spacing(self):
        CHARACTER_HEIGHT = 20
        lineHeight = CHARACTER_HEIGHT * float(prefs['line_height'])
        lineSpacing = lineHeight - CHARACTER_HEIGHT
        paragraphSpacing = lineSpacing + (
            lineHeight * float(prefs['para_spacing'])
        )
        return lineSpacing, paragraphSpacing

    def _hide_help_screen(self, event=None):
        self._helpScreen.pack_forget()
        prefs['show_help_screen'] = False
        return 'break'

    def _hide_footer_bar(self, event=None):
        self._footerBar.pack_forget()
        prefs['show_footer_bar'] = False
        return 'break'

    def _increase_screen_size(self, event=False):
        resolutionIndex = int(prefs['resolution_index'])
        if resolutionIndex < len(RESOLUTIONS) - 1:
            resolutionIndex += 1
            prefs['resolution_index'] = resolutionIndex
            if check_editor_settings(self._root):
                self._reconfigure_screen()

    def _reconfigure_screen(self):
        resolutionIndex = int(prefs['resolution_index'])
        height, width = RESOLUTIONS[resolutionIndex]
        scale = height / DEFAULT_HEIGHT
        paddingX = round(int(prefs['padding_x']) * scale)
        fontSize = self._fontSizes[resolutionIndex]
        self._statusBar.set_font(fontSize)
        self._helpScreen.set_font(fontSize, scale)
        self._footerBar.set_font(fontSize)
        self._editorWindow.configure(
            height=height,
            width=width,
        )
        lineSpacing, paragraphSpacing = self._get_spacing()
        self._textEditor.configure(
            spacing2=round(lineSpacing * scale),
            spacing3=round(paragraphSpacing * scale),
            padx=paddingX,
            pady=round(int(prefs['padding_y']) * scale),
            font=(prefs['font_name'], fontSize,),
        )
        self._textEditor.configure_font((prefs['font_name'], fontSize,))

    def _show_help_screen(self, event=None):
        if self._textEditor.winfo_manager():
            self._textEditor.pack_forget()
        self._helpScreen.pack(fill='x', side='top')
        self._textEditor.pack(fill='both', expand=True)
        prefs['show_help_screen'] = True
        return 'break'

    def _show_footer_bar(self, event=None):
        if self._textEditor.winfo_manager():
            self._textEditor.pack_forget()
        self._footerBar.pack(fill='x', side='bottom')
        self._textEditor.pack(fill='both', expand=True)
        prefs['show_footer_bar'] = True
        return 'break'

    def _toggle_help(self, event=None):
        if self._helpScreen.winfo_manager():
            self._hide_help_screen()
        else:
            self._show_help_screen()
        return 'break'

    def _toggle_display(self, event=None):
        if self._footerBar.winfo_manager():
            self._hide_footer_bar()
            self._statusBar.normal()
        else:
            self._show_footer_bar()
            self._statusBar.highlight()
        return 'break'

