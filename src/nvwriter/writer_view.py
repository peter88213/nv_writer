"""Provide a modal window class for distraction free writing.

Copyright (c) 2025-2026 Peter Triesberger
For further information see https://github.com/peter88213/nv_writer
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
from configparser import ConfigParser
import os
from tkinter import font as tkFont
from tkinter import ttk

from nvlib.novx_globals import CH_ROOT
from nvwriter.editor_box import EditorBox
from nvwriter.footer_bar import FooterBar
from nvwriter.help_screen import HelpScreen
from nvwriter.nvwriter_globals import DEFAULT_HEIGHT
from nvwriter.nvwriter_globals import FEATURE
from nvwriter.nvwriter_globals import MAX_CH_PER_LINE
from nvwriter.nvwriter_globals import MIN_FONT_SIZE
from nvwriter.nvwriter_globals import PRJ_CONFIG_FILE
from nvwriter.nvwriter_globals import RECENT
from nvwriter.nvwriter_globals import RECENT_POSITION
from nvwriter.nvwriter_globals import RECENT_SECTION
from nvwriter.nvwriter_globals import RESOLUTIONS
from nvwriter.nvwriter_globals import SCROLLBAR_WIDTH
from nvwriter.nvwriter_globals import check_editor_settings
from nvwriter.nvwriter_globals import prefs
from nvwriter.platform.platform_settings import KEYS
from nvwriter.platform.platform_settings import PLATFORM
from nvwriter.section_content_validator import SectionContentValidator
from nvwriter.status_bar import StatusBar
from nvwriter.text_mode_dialogs import TextModeDialogs
from nvwriter.writer_locale import _
import tkinter as tk


class WriterView(tk.Toplevel):

    HELP_PAGE = 'nv_writer/operation.html'

    def __init__(
        self,
        model,
        view,
        controller,
    ):
        self._mdl = model
        self._ui = view
        self._ctrl = controller
        self._focus_app_window(False)

        tk.Toplevel.__init__(self, bg=prefs['color_ambient'])
        self.grab_set()
        self.focus()

        self._section = None
        self._scId = None
        self.wordCounter = self._mdl.nvService.get_word_counter()
        self._initialWc = 0
        self._actualWordCount = None

        self.attributes('-fullscreen', True)
        check_editor_settings(self)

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
            self,
            height=height,
            width=width,
        )
        self._editorWindow.pack(expand=True,)
        self._editorWindow.pack_propagate(0)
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
        self._sectionEditor = EditorBox(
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
        self._sectionEditor.pack(fill='both', expand=True)

        #--- Add a dialog bar to the editor window.
        self._dialogs = TextModeDialogs(self._editorWindow)
        self._dialogs.set_font(fontSize)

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

        #--- Key bindings.
        keyBindings = [
            (KEYS.INCREASE_SIZE, self._increase_screen_size),
            (KEYS.DECREASE_SIZE, self._decrease_screen_size),
            (KEYS.PREVIOUS, self._load_prev),
            (KEYS.NEXT, self._load_next),
            (KEYS.OPEN_HELP, self._open_help),
            (KEYS.QUIT_PROGRAM, self.on_quit),
            (KEYS.END_WRITING_MODE, self.on_quit),
            (KEYS.UPDATE_WORDCOUNT, self._show_wordcount),
            (KEYS.SPLIT_SECTION, self._split_section),
            (KEYS.CREATE_SECTION, self._create_section),
            (KEYS.CLONE_SECTION, self._clone_section),
            (KEYS.COMMENT, self._comment),
            (KEYS.ITALIC, self._emphasis),
            (KEYS.BOLD, self._strong_emphasis),
            (KEYS.PLAIN, self._plain),
            (KEYS.SAVE, self._save_project),
            (KEYS.TOGGLE_FOOTER_BAR, self._toggle_display),
            (KEYS.TOGGLE_HELP, self._toggle_help),
            (KEYS.UPPER_CASE, self._to_uppercase),
            (KEYS.LOWER_CASE, self._to_lowercase),
            (KEYS.CAPITALIZE, self._capitalize),
            (KEYS.TOGGLE_CASE, self._toggle_case),
        ]
        if PLATFORM == 'ix':
            # the keys on the numeric keypad must be explicitly assigned
            keyBindings.extend(
                [
                    (KEYS.INCREASE_SIZE_KP, self._increase_screen_size),
                    (KEYS.DECREASE_SIZE_KP, self._decrease_screen_size),
                    (KEYS.NEXT_KP, self._load_next),
                    (KEYS.PREVIOUS_KP, self._load_prev),
                ]
            )
        for key, callback in keyBindings:
            self._sectionEditor.bind(key[0], callback)

        #--- Event bindings.
        eventBindings = (
            ('<<load_next>>', self._load_next),
            ('<<on_quit>>', self.on_quit),
            ('<<load_prev>>', self._load_prev),
            ('<<split_section>>', self._split_section),
            ('<<clone_section>>', self._clone_section),
            ('<<new_section>>', self._create_section),
            ('<<save>>', self._save_project),
        )
        for sequence, callback in eventBindings:
            self.bind(sequence, callback)

        self.protocol("WM_DELETE_WINDOW", self.on_quit)

        #--- Configure the editor.
        self._set_wc_mode()
        self._doAskForConfirmation = prefs['ask_for_confirmation']

        #--- Provide validator, just for debugging.
        self._validator = SectionContentValidator()

        #--- Project-specific configuration
        fields = self._mdl.novel.fields
        fields.pop('writer-last-position', None)
        self._mdl.novel.fields = fields
        # removing entry from version 0.19.1, if any
        # TODO: drop this when preparing the final release

        prjDir, __ = os.path.split(self._mdl.prjFile.filePath)
        self.prjConfigFile = os.path.join(prjDir, PRJ_CONFIG_FILE)
        prjConfig = ConfigParser()
        prjConfig.read(self.prjConfigFile)
        try:
            recent = prjConfig[RECENT]
        except:
            lastScId = lastCursorPos = None
        else:
            lastScId = recent.get(RECENT_SECTION, None)
            lastCursorPos = recent.get(RECENT_POSITION, None)
            if not self._is_editable(lastScId):
                lastScId = lastCursorPos = None

        #--- Load the section content into the text editor.
        scId = self._ui.selectedNode
        cursorPos = '1.0'
        if self._is_editable(scId):
            if scId == lastScId:
                cursorPos = lastCursorPos
        elif lastScId is not None:
            scId = lastScId
            cursorPos = lastCursorPos
        else:
            scId = self._get_first_editable_section()
            if scId is None:
                self.on_quit()
                return

        self._load_section(scId, cursorPos=cursorPos)

    def on_quit(self, event=None):
        """Exit the editor. Apply changes, if possible."""
        if not self._apply_changes_after_asking():
            return 'break'

        # Save the last edited section and the cursor position.
        prjConfig = ConfigParser()
        prjConfig.add_section(RECENT)
        prjConfig.set(RECENT, RECENT_SECTION, self._scId)
        prjConfig.set(
            RECENT,
            RECENT_POSITION,
            self._sectionEditor.index('insert'),
        )
        with open(self.prjConfigFile, 'w') as f:
            prjConfig.write(f)

        self._focus_app_window(True)
        self.destroy()

    def _apply_changes(self, event=None):
        # Transfer the editor content to the project, if modified.
        if not self._scId in self._mdl.novel.sections:
            return

        sectionText = self._get_edited_section_content()
        if sectionText or self._section.sectionContent:
            if self._section.sectionContent != sectionText:
                self._section.sectionContent = sectionText

    def _apply_changes_after_asking(self, event=None):
        """Transfer the editor content to the project.
        
        If modified. Ask first.
        """
        if not self._scId in self._mdl.novel.sections:
            return True

        sectionText = self._get_edited_section_content()
        if sectionText or self._section.sectionContent:
            if self._section.sectionContent != sectionText:
                result = self._confirm(message=_('Apply section changes?'))
                if result is None:
                    return False

                if result:
                    self._section.sectionContent = sectionText
        return True

    def _capitalize(self, event=None):
        self._sectionEditor.capitalize()
        return 'break'

    def _comment(self, event=None):
        self._sectionEditor.comment()
        return 'break'

    def _confirm(self, message):
        if self._doAskForConfirmation:
            return self._dialogs.ask_yes_no_cancel(
                message=message, title=FEATURE, parent=self
            )
        else:
            return True

    def _clone_section(self, event=None):
        """Create a duplicate of the loaded section and add it to the novel.
        
        - Place the cloned section after the original. 
        - The cloned section's type is "unused".
        - Keep editing the original section.
        """
        self._apply_changes()
        self._mdl.clone_section(self._scId)
        self._statusBar.set_status_cloned()

    def _create_section(self, event=None):
        # Create a new section after the currently edited section.
        # On success, return the ID of the new section,
        # otherwise return None.
        # Add a section after the currently edited section.
        thisNode = self._scId
        sceneKind = self._mdl.novel.sections[self._scId].scene
        if sceneKind == 1:
            sceneKind = 2
        elif sceneKind == 2:
            sceneKind = 1
        newId = self._ctrl.add_new_section(
            targetNode=thisNode,
            scType=self._mdl.novel.sections[self._scId].scType,
            scene=sceneKind,
            )
        # Go to the new section.
        self._load_next()
        self._doAskForConfirmation = False
        return newId

    def _decrease_screen_size(self, event=False):
        resolutionIndex = int(prefs['resolution_index'])
        if resolutionIndex > 0:
            resolutionIndex -= 1
            prefs['resolution_index'] = resolutionIndex
            self._reconfigure_screen()

    def _emergency_exit(self, message='Conversion error', detail=''):
        self._focus_app_window(True)
        self.destroy()
        self._ui.show_error(
            message=message,
            detail=(
                'Distraction-free mode aborted '
                'in order not to cause damage to your project. '
                'You can ignore the following "Unexpected Error" message '
                'and continue without distraction-free mode.'
                f'{detail}'
            ),
            title='nv_writer debug message',
        )
        raise UserWarning('nv_writer aborted to prevent damage.')

    def _emphasis(self, event=None):
        if self._sectionEditor.emphasis():
            self._statusBar.set_status_modified(True)
        return 'break'

    def _focus_app_window(self, giveFocus):
        if giveFocus:
            if PLATFORM == 'win':
                self._ui.root.deiconify()
            self._ui.root.lift()
        else:
            if PLATFORM == 'win':
                self._ui.root.iconify()

    def _freeze_wordcount(self, event=None):
        self._statusBar.set_wordcount(
            f'{KEYS.UPDATE_WORDCOUNT[1]}: {_("Count words")}'
        )

    def _get_edited_section_content(self):
        try:
            sectionText = self._sectionEditor.get_text()
            self._validator.validate_section(sectionText)
        except:
            savedText = self._sectionEditor.get('1.0', 'end')
            emergencyFile = f'{self._mdl.prjFile.filePath}_{self._scId}.txt'
            with open(emergencyFile, 'w', encoding='utf-8') as f:
                f.write(savedText)
            self._emergency_exit(
                detail=(
                    '\n\nThe edited section is saved as plain text in '
                    f'"{emergencyFile}".'
                ),
            )
        else:
            return sectionText

    def _get_first_editable_section(self):
        result = None
        for chId in self._mdl.novel.tree.get_children(CH_ROOT):
            for scId in self._mdl.novel.tree.get_children(chId):
                if self._is_editable(scId):
                    result = scId
                    break
            if result is not None:
                break
        return result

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
            if check_editor_settings(self):
                self._reconfigure_screen()

    def _is_editable(self, scId):
        if not scId in self._mdl.novel.sections:
            return False

        return self._mdl.novel.sections[scId].scType == 0

    def _load_next(self, event=None):
        """Load the next section in the tree."""
        if not self._apply_changes_after_asking():
            return

        nextNode = self._ui.tv.next_node(self._scId)
        while nextNode and not self._is_editable(nextNode):
            nextNode = self._ui.tv.next_node(nextNode)
        if nextNode:
            self._load_section(nextNode)

    def _load_prev(self, event=None):
        """Load the previous section in the tree."""
        if not self._apply_changes_after_asking():
            return

        prevNode = self._ui.tv.prev_node(self._scId)
        while prevNode and not self._is_editable(prevNode):
            prevNode = self._ui.tv.prev_node(prevNode)
        if prevNode:
            self._load_section(prevNode)

    def _load_section(self, scId, cursorPos='1.0'):
        """Load the section content into the text editor."""
        self._sectionEditor.unbind("<<Modified>>")
        self._ui.tv.go_to_node(scId)
        self._section = self._mdl.novel.sections[scId]
        self._scId = scId
        self._sectionEditor.clear()
        try:
            msg = 'Cannot load text.'
            self._sectionEditor.set_text(self._section.sectionContent)
            msg = 'Validation error.'
            self._validator.validate_section(self._sectionEditor.get_text())
        except:
            self._emergency_exit(message=msg)

        try:
            self._sectionEditor.mark_set('insert', cursorPos)
            self._sectionEditor.see('insert')
        except:
            pass

        chId = self._mdl.novel.tree.parent(scId)

        self._statusBar.set_breadcrumbs(
            self._mdl.novel.title,
            self._mdl.novel.chapters[chId].title,
            self._section.title
        )
        self._initialWc = self.wordCounter.get_word_count(
            self._sectionEditor.get('1.0', 'end')
        )
        self._show_wordcount(wc=self._initialWc)
        self._reset_modified_flag()
        self._sectionEditor.bind(
            "<<Modified>>",
            self._update_modified_flag
        )
        self._doAskForConfirmation = prefs['ask_for_confirmation']
        self._sectionEditor.focus()

    def _open_help(self, event=None):
        self._ctrl.open_help(page=self.HELP_PAGE)
        return 'break'

    def _plain(self, event=None):
        if self._sectionEditor.plain():
            self._statusBar.set_status_modified(True)
        return 'break'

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
        self._sectionEditor.configure(
            spacing2=round(lineSpacing * scale),
            spacing3=round(paragraphSpacing * scale),
            padx=paddingX,
            pady=round(int(prefs['padding_y']) * scale),
            font=(prefs['font_name'], fontSize,),
        )
        self._sectionEditor.configure_font((prefs['font_name'], fontSize,))

    def _reset_modified_flag(self, event=None):
        self._statusBar.set_status_modified(False)
        self._sectionEditor.edit_modified(False)

    def _save_project(self, event=None):
        self._sectionEditor.edit_modified(False)
        self._apply_changes()
        self._ctrl.save_project()
        self._statusBar.set_status_saved()

    def _set_wc_mode(self):
        if prefs['live_wordcount']:
            self.bind('<KeyRelease>', self._show_wordcount)
            self.unbind('<space>')
        else:
            self.unbind('<KeyRelease>')
            self.bind('<space>', self._freeze_wordcount)

    def _show_help_screen(self, event=None):
        if self._sectionEditor.winfo_manager():
            self._sectionEditor.pack_forget()
        self._helpScreen.pack(fill='x', side='top')
        self._sectionEditor.pack(fill='both', expand=True)
        prefs['show_help_screen'] = True
        return 'break'

    def _show_footer_bar(self, event=None):
        if self._sectionEditor.winfo_manager():
            self._sectionEditor.pack_forget()
        self._footerBar.pack(fill='x', side='bottom')
        self._sectionEditor.pack(fill='both', expand=True)
        prefs['show_footer_bar'] = True
        return 'break'

    def _show_wordcount(self, event=None, wc=None):
        # Display the word count on the status bar.
        if wc is None:
            wc = self.wordCounter.get_word_count(
                self._sectionEditor.get('1.0', 'end')
            )
        self._actualWordCount = wc
        diff = wc - self._initialWc
        text = f'{wc} {_("words")} ({diff} {_("new")})'
        self._statusBar.set_wordcount(text)

    def _split_section(self, event=None):
        # Split a section at the cursor position.
        if not self._dialogs.ask_yes_no(
            message=_('Move the text from the cursor position to the end into a new section?'),
            title=FEATURE,
            parent=self,
        ):
            return

        # Add a new section.
        thisNode = self._scId
        sceneKind = self._mdl.novel.sections[self._scId].scene
        if sceneKind == 1:
            sceneKind = 2
        elif sceneKind == 2:
            sceneKind = 1
        newId = self._ctrl.add_new_section(
            targetNode=thisNode,
            appendToPrev=True,
            scType=self._mdl.novel.sections[self._scId].scType,
            scene=sceneKind,
            status=self._mdl.novel.sections[self._scId].status
        )
        if newId:

            # Cut the actual section's content from the cursor position
            # to the end.
            newContent = self._sectionEditor.get_text(
                'insert',
                'end'
            ).strip(' \n')
            self._sectionEditor.delete('insert', 'end')
            self._apply_changes()

            # Copy the section content to the new section.
            self._mdl.novel.sections[newId].sectionContent = newContent

            # Copy the viewpoint character.
            self._mdl.novel.sections[newId].viewpoint = (
                self._mdl.novel.sections[self._scId].viewpoint
            )

            # Go to the new section.
            self._load_next()
            self._doAskForConfirmation = False

    def _strong_emphasis(self, event=None):
        if self._sectionEditor.strong_emphasis():
            self._statusBar.set_status_modified(True)
        return 'break'

    def _to_lowercase(self, event=None):
        self._sectionEditor.to_lowercase()
        return 'break'

    def _to_uppercase(self, event=None):
        self._sectionEditor.to_uppercase()
        return 'break'

    def _toggle_case(self, event=None):
        self._sectionEditor.toggle_case()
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

    def _update_modified_flag(self, event=None):
        if self._sectionEditor.edit_modified():
            self._statusBar.set_status_modified(True)
            if not prefs['live_wordcount']:
                self._freeze_wordcount()
        else:
            self._reset_modified_flag()

