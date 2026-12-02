from tkinter import Frame
from tkinter.font import Font, nametofont

# noinspection unresolved-references
from myNotebook import (
    Button as nbButton,
    Checkbutton as nbCheckbutton,
    EntryMenu as nbEntryMenu,
    Frame as nbFrame,
    Label as nbLabel,
)

from .config import Config
from .module import Module


class Preferences(Module):
    frame: nbFrame

    # noinspection unused-parameter
    def get_frame(self, parent: Frame, cmdr: str, is_beta: bool) -> nbFrame:
        self.frame = nbFrame(parent)
        self.frame.columnconfigure(0, weight=0)
        section_font: Font = nametofont("TkDefaultFont").copy()
        section_font.configure(weight="bold")
        row: int = 0
        nbLabel(self.frame, text="Modes", font=section_font).grid(row=row, column=0)
        row += 1
        nbLabel(self.frame, text="General Trade", font=section_font).grid(row=row, column=0)
        row += 1
        nbCheckbutton(
            self.frame,
            text=str(Config.MODES.GENERAL_TRADE.ENABLED).title(),
            variable=Config.MODES.GENERAL_TRADE.ENABLED.tk_var(),
            onvalue=True,
            offvalue=False
        ).grid(row=row, column=0)
        row += 1
        nbLabel(self.frame, text="Colonization", font=section_font).grid(row=row, column=0)
        return self.frame

    @staticmethod
    def _toggle_api_key_visibility(entry: nbEntryMenu):
        chars = ["", "*"]
        entry.config(show=chars[1 - chars.index(entry.cget("show"))])

    # noinspection unused-parameter
    def save(self, cmdr: str, is_beta: bool):
        Config.save_all()
        self.logger.debug("Preferences saved")
