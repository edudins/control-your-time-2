"""A text field that suggests remembered task descriptions."""

import tkinter as tk


class SuggestingEntry(tk.Entry):
    """An entry with a list of matches under it.

    Down and Up choose a match, Enter, Tab or a click takes it, Escape
    closes the list. Enter with nothing chosen calls on_submit.
    """

    def __init__(self, parent, suggest, on_submit, **options):
        self.text = tk.StringVar(parent)
        super().__init__(parent, textvariable=self.text, **options)
        self.suggest = suggest
        self.on_submit = on_submit
        self.matches = tk.Listbox(parent, font=options.get("font"), activestyle="none")
        self.is_open = False

        self.text.trace_add("write", lambda *_: self.refresh())
        self.bind("<Down>", lambda event: self.move(1))
        self.bind("<Up>", lambda event: self.move(-1))
        self.bind("<Return>", self.submit)
        self.bind("<KP_Enter>", self.submit)
        self.bind("<Tab>", self.complete)
        self.bind("<Escape>", lambda event: self.close())
        self.bind("<FocusOut>", lambda event: self.close())
        self.matches.bind("<Button-1>", self.click)

    def refresh(self):
        """Show the matches for the current text."""
        typed = self.text.get()
        found = self.suggest(typed) if typed.strip() else []
        self._show([task for task in found if task != typed])

    def _show(self, tasks):
        self.matches.delete(0, "end")
        if not tasks:
            self.close()
            return
        self.matches.insert("end", *tasks)
        self.matches.config(height=len(tasks))
        self.matches.place(in_=self, x=0, rely=1.0, relwidth=1.0)
        self.matches.lift()
        self.is_open = True

    def close(self):
        self.matches.place_forget()
        self.matches.selection_clear(0, "end")
        self.is_open = False

    def chosen(self):
        selected = self.matches.curselection()
        return selected[0] if self.is_open and selected else None

    def move(self, step):
        if not self.is_open:
            self._show(self.suggest(self.text.get()))  # also when empty
            if not self.is_open:
                return "break"
        index = self.chosen()
        if index is None:
            index = 0 if step > 0 else self.matches.size() - 1
        else:
            index = (index + step) % self.matches.size()
        self.matches.selection_clear(0, "end")
        self.matches.selection_set(index)
        return "break"

    def take(self, index):
        self.text.set(self.matches.get(index))
        self.icursor("end")
        self.close()

    def complete(self, event=None):
        """Tab takes the chosen match, or the first one."""
        if not self.is_open:
            return None  # let Tab move the focus as usual
        self.take(self.chosen() or 0)
        return "break"

    def submit(self, event=None):
        index = self.chosen()
        if index is None:
            self.close()
            self.on_submit()
        else:
            self.take(index)
        return "break"

    def click(self, event):
        self.take(self.matches.nearest(event.y))
        return "break"  # keeps the focus in the entry
