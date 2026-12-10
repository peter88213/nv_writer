"""Provide a controller mixin class for WriterView. 

Copyright (c) 2026 Peter Triesberger
For further information see https://github.com/peter88213/
License: GNU GPLv3 (https://www.gnu.org/licenses/gpl-3.0.en.html)
"""
from configparser import ConfigParser
import os

from nvlib.novx_globals import CH_ROOT
from nvwriter.nvwriter_globals import FEATURE
from nvwriter.nvwriter_globals import PRJ_CONFIG_FILE
from nvwriter.nvwriter_globals import RECENT
from nvwriter.nvwriter_globals import RECENT_POSITION
from nvwriter.nvwriter_globals import RECENT_SECTION
from nvwriter.nvwriter_globals import prefs
from nvwriter.platform.platform_settings import KEYS
from nvwriter.platform.platform_settings import PLATFORM
from nvwriter.section_content_validator import SectionContentValidator
from nvwriter.writer_locale import _


class WriterCtrl:

    HELP_PAGE = 'nv_writer/operation.html'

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
            self._textEditor.index('insert'),
        )
        with open(self.prjConfigFile, 'w') as f:
            prjConfig.write(f)

        self._focus_app_window(True)
        self._root.destroy()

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

    def _bind_events(self):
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
            self._textEditor.bind(key[0], callback)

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
            self._root.bind(sequence, callback)

        self._root.protocol("WM_DELETE_WINDOW", self.on_quit)

    def _clone_section(self, event=None):
        """Create a duplicate of the loaded section and add it to the novel.
        
        - Place the cloned section after the original. 
        - The cloned section's type is "unused".
        - Keep editing the original section.
        """
        self._apply_changes()
        self._mdl.clone_section(self._scId)

    def _capitalize(self, event=None):
        self._textEditor.capitalize()
        return 'break'

    def _comment(self, event=None):
        self._textEditor.comment()
        return 'break'

    def _confirm(self, message):
        if self._askForConfirmation:
            return self._ui.ask_yes_no_cancel(
                message=message, title=FEATURE, parent=self
            )
        else:
            return True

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
        self._askForConfirmation = False
        return newId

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
        if self._textEditor.emphasis():
            self._statusBar.set_modified(True)
        return 'break'

    def _freeze_wordcount(self, event=None):
        self._statusBar.set_wordcount(
            f'{KEYS.UPDATE_WORDCOUNT[1]}: {_("Count words")}'
        )

    def _get_edited_section_content(self):
        try:
            sectionText = self._textEditor.get_text()
            self._validator.validate_section(sectionText)
        except:
            savedText = self._textEditor.get('1.0', 'end')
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

    def _initialize_editor(self):
        self._askForConfirmation = prefs['ask_for_confirmation']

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
        self._textEditor.unbind("<<Modified>>")
        self._ui.tv.go_to_node(scId)
        self._section = self._mdl.novel.sections[scId]
        self._scId = scId
        self._textEditor.clear()
        try:
            msg = 'Cannot load text.'
            self._textEditor.set_text(self._section.sectionContent)
            msg = 'Validation error.'
            self._validator.validate_section(self._textEditor.get_text())
        except:
            self._emergency_exit(message=msg)

        try:
            self._textEditor.mark_set('insert', cursorPos)
            self._textEditor.see('insert')
        except:
            pass

        chId = self._mdl.novel.tree.parent(scId)

        self._statusBar.set_breadcrumbs(
            self._mdl.novel.title,
            self._mdl.novel.chapters[chId].title,
            self._section.title
        )
        self._initialWc = self.wordCounter.get_word_count(
            self._textEditor.get('1.0', 'end')
        )
        self._show_wordcount(wc=self._initialWc)
        self._reset_modified_flag()
        self._textEditor.bind(
            "<<Modified>>",
            self._update_modified_flag
        )
        self._askForConfirmation = prefs['ask_for_confirmation']
        self._textEditor.focus()

    def _open_help(self, event=None):
        self._ctrl.open_help(page=self.HELP_PAGE)
        return 'break'

    def _plain(self, event=None):
        if self._textEditor.plain():
            self._statusBar.set_modified(True)
        return 'break'

    def _reset_modified_flag(self, event=None):
        self._statusBar.set_modified(False)
        self._textEditor.edit_modified(False)

    def _save_project(self, event=None):
        self._textEditor.edit_modified(False)
        self._apply_changes()
        self._ctrl.save_project()
        self._statusBar.set_saved()

    def _set_wc_mode(self):
        if prefs['live_wordcount']:
            self._root.bind('<KeyRelease>', self._show_wordcount)
            self._root.unbind('<space>')
        else:
            self._root.unbind('<KeyRelease>')
            self._root.bind('<space>', self._freeze_wordcount)

    def _show_wordcount(self, event=None, wc=None):
        # Display the word count on the status bar.
        if wc is None:
            wc = self.wordCounter.get_word_count(
                self._textEditor.get('1.0', 'end')
            )
        self._actualWordCount = wc
        diff = wc - self._initialWc
        text = f'{wc} {_("words")} ({diff} {_("new")})'
        self._statusBar.set_wordcount(text)

    def _split_section(self, event=None):
        # Split a section at the cursor position.
        if not self._ui.ask_yes_no(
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
            newContent = self._textEditor.get_text(
                'insert',
                'end'
            ).strip(' \n')
            self._textEditor.delete('insert', 'end')
            self._apply_changes()

            # Copy the section content to the new section.
            self._mdl.novel.sections[newId].sectionContent = newContent

            # Copy the viewpoint character.
            self._mdl.novel.sections[newId].viewpoint = (
                self._mdl.novel.sections[self._scId].viewpoint
            )

            # Go to the new section.
            self._load_next()
            self._askForConfirmation = False

    def _strong_emphasis(self, event=None):
        if self._textEditor.strong_emphasis():
            self._statusBar.set_modified(True)
        return 'break'

    def _to_lowercase(self, event=None):
        self._textEditor.to_lowercase()
        return 'break'

    def _to_uppercase(self, event=None):
        self._textEditor.to_uppercase()
        return 'break'

    def _toggle_case(self, event=None):
        self._textEditor.toggle_case()
        return 'break'

    def _update_modified_flag(self, event=None):
        if self._textEditor.edit_modified():
            self._statusBar.set_modified(True)
            if not prefs['live_wordcount']:
                self._freeze_wordcount()
        else:
            self._reset_modified_flag()

