[Home](https://peter88213.github.io/novelibre-en/) > nv_writer plugin

---



The [novelibre](https://peter88213.github.io/novelibre-en/) Python program helps authors organize novels.  

*nv_writer* is a "distraction free editor" plugin for novelibre. 
Just press `F11`, and the editor window opens instantly with the selected section loaded. 
Change the sections via `Ctrl`-`PgUp` and `Ctrl`-`PgDn`, or create new sections with `Ctrl`-`N`. 
Although mouse operations are possible, the editor can be operated entirely via the keyboard. 

With the menu displayed, it resembles a DOS word processor:

![Screenshot](docs/Screenshots/screen01.png)

You can choose a color scheme according to your taste: 

![Screenshot](docs/Screenshots/screen02.png)

Hiding the menu might give you a typewriter feel:

![Screenshot](docs/Screenshots/screen03.png)

You can adjust the size of the editor window to fill high-resolution notebook screens:

![Screenshot](docs/Screenshots/screen04.png)

The most essential keyboard shortcuts can be viewed on a help screen.

![Screenshot](docs/Screenshots/screen05.png)


## Features

- Full screen mode with an editor window that resembles a 14" monochrome or EGA monitor as used with the early PCs.
- A simple, mainly keyboard-operated text editor box without spell checker and search capability.
- A basic function menu can be folded in at the bottom via `F3`.
- Help can be called up via `F1`.
- Emphasized text is displayed slanted, strongly emphasized text is displayed in bold. 
- The word count is displayed for the currently loaded section. Both the total word count and the change made during the current session are shown. 
- The application is ready for internationalization with GNU gettext. A German localization is provided. 
- Editor features:
    - Text selection.
    - Formatting via keyboard shortcuts: Emphasis, strong emphasis, and plain. 
    - Copy/Cut/Paste to/from the clipboard.
    - Undo/Redo.
    - Create a new section after the current one.
    - Split the section at the cursor position.
    - Switch to the next or previous section.


## Requirements

- [novelibre](https://peter88213.github.io/novelibre-en/) version $ApiVersion+

## Download and install

### Default: Executable Python zip archive

Download the latest release [nv_writer_v$Version.pyz](https://github.com/peter88213/nv_writer/raw/main/dist/nv_writer_v$Version.pyz) ($PyzSize)

- Launch *nv_writer_v$Version.pyz* by double-clicking (Windows desktop),
- or execute `python nv_writer_v$Version.pyz` (Windows), resp. `python3 nv_writer_v$Version.pyz` (Linux) on the command line.

> **Important**
>
> Many web browsers recognize the download as an executable file and offer to open it immediately. 
> This starts the installation under Windows.
> 
> However, depending on your security settings, your browser may 
> initially  refuse  to download the executable file. 
> In this case, your confirmation or an additional action is required. 
> If this is not possible, you have the option of downloading 
> the zip file. 


### Alternative: Zip file

The package is also available in zip format: [nv_writer_v$Version.zip](https://github.com/peter88213/nv_writer/raw/main/dist/nv_writer_v$Version.zip) ($ZipSize)

- Extract the *nv_writer_v$Version* folder from the downloaded zipfile "nv_writer_v$Version.zip".
- Move into this new folder and launch *setup.py* by double-clicking (Windows/Linux desktop), 
- or execute `python setup.py` (Windows), resp. `python3 setup.py` (Linux) on the command line.

---

[Changelog](docs/changelog.md)

## Usage

See the [instructions for use](https://peter88213.github.io/nvhelp-en/nv_writer/)

---

## License

This is Open Source software, and the *nv_writer* plugin is licensed under GPLv3. See the
[GNU General Public License website](https://www.gnu.org/licenses/gpl-3.0.en.html) for more
details, or consult the [LICENSE](https://github.com/peter88213/nv_writer?tab=GPL-3.0-1-ov-file) file.
