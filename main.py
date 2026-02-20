import tkinter as tk
from tkinter import font as tkfont
import io
import contextlib
import traceback
import keyword
import re

try:
    from pygments import lex
    from pygments.token import Token
    from pygments.lexers import PythonLexer
    PYGMENTS_AVAILABLE = True
except ImportError:
    PYGMENTS_AVAILABLE = False


class SimpleIDE:

    def __init__(self, root):
        self.root = root
        self.root.title("Simple Python IDE")
        self.root.geometry("800x600")

        self.font = tkfont.Font(family="Courier", size=10)
        self.theme = "light"

        self.create_widgets()
        self.setup_tags()
        self._apply_light_theme()

        self.code_text.bind("<KeyRelease>", self.on_key_release)
        self.code_text.bind("<<Modified>>", self.on_modified)
        self.code_text.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<Control-r>", lambda e: self.run_code())

        self.code_text.insert("1.0", 'print("Лучше иди на завод")')
        self.highlight_syntax()
        self.update_line_numbers()

        self.update_line_numbers()

    def create_widgets(self):
        self.button_frame = tk.Frame(self.root)
        self.button_frame.pack(side="top", fill="x", pady=5)

        self.buttons_container = tk.Frame(self.button_frame)
        self.buttons_container.pack(side="right")

        self.run_button = tk.Button(
            self.buttons_container,
            text="Запуск",
            command=self.run_code
        )
        self.run_button.pack(side="left")

        self.theme_button = tk.Button(
            self.buttons_container,
            text="Тема: светлая",
            command=self.toggle_theme
        )
        self.theme_button.pack(side="left")

        self.code_frame = tk.Frame(self.root)
        self.code_frame.pack(fill="both", expand=True, side="top")

        self.line_numbers = tk.Text(
            self.code_frame,
            width=4,
            font=self.font,
            wrap="none",
            takefocus=0,
            highlightthickness=0,
            padx=5,
            pady=5
        )
        self.line_numbers.pack(side="left", fill="y")

        self.code_text = tk.Text(
            self.code_frame,
            font=self.font,
            wrap="none",
            undo=True,
            height=20,
            padx=5,
            pady=5
        )
        self.code_text.pack(side="left", fill="both", expand=True)

        self.scrollbar = tk.Scrollbar(self.code_frame, command=self.on_scroll)
        self.scrollbar.pack(side="right", fill="y")

        self.code_text.config(yscrollcommand=self.set_scroll)
        self.line_numbers.config(yscrollcommand=self.set_scroll)

        self.output_frame = tk.Frame(self.root)
        self.output_frame.pack(fill="both", side="bottom")

        self.output_label = tk.Label(
            self.output_frame,
            text="Вывод результата",
            font=self.font,
            anchor="center",
            padx=5
        )
        self.output_label.pack(fill="x", side="top")

        self.output_text = tk.Text(
            self.output_frame,
            font=self.font,
            wrap="word",
            height=10,
            state="disabled"
        )
        self.output_text.pack(fill="both", expand=True, side="top")

    def on_scroll(self, *args):
        self.code_text.yview(*args)
        self.line_numbers.yview(*args)

    def set_scroll(self, first, last):
        self.scrollbar.set(first, last)

    def update_line_numbers(self, event=None):
        lines = int(self.code_text.index('end-1c').split('.')[0])
        numbers = "\n".join(str(i+1) for i in range(lines))
        self.line_numbers.config(state="normal")
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", numbers)
        self.line_numbers.config(state="disabled")

    def setup_tags(self):
        self.code_text.tag_configure("keyword", foreground="blue")
        self.code_text.tag_configure("comment", foreground="green")
        self.code_text.tag_configure("string", foreground="orange")
        self.code_text.tag_configure("number", foreground="purple")
        self.code_text.tag_configure("builtin", foreground="darkred")

        self.keywords = set(keyword.kwlist)
        self.builtins = {"print", "len", "range", "int", "str", "list", "dict", "set", "open"}

        self.output_text.tag_configure("error", foreground="red")

    def toggle_theme(self):
        if self.theme == "light":
            self.theme = "dark"
            self.theme_button.config(text="Тема: темная")
            self._apply_dark_theme()
        else:
            self.theme = "light"
            self.theme_button.config(text="Тема: светлая")
            self._apply_light_theme()

    def _apply_light_theme(self):
        self.root.config(bg='SystemButtonFace')
        self.button_frame.config(bg='SystemButtonFace')
        self.code_frame.config(bg='SystemButtonFace')

        self.line_numbers.config(bg='#f0f0f0', fg='#333', insertbackground='black')
        self.code_text.config(bg='white', fg='black', insertbackground='black')
        self.output_text.config(bg='white', fg='black', insertbackground='black')

        self.run_button.config(bg='SystemButtonFace', fg='black', activebackground='SystemButtonFace')
        self.theme_button.config(bg='SystemButtonFace', fg='black', activebackground='SystemButtonFace')

        self.output_label.config(bg='SystemButtonFace', fg='black')

        self.code_text.tag_configure("keyword", foreground="blue")
        self.code_text.tag_configure("comment", foreground="green")
        self.code_text.tag_configure("string", foreground="orange")
        self.code_text.tag_configure("number", foreground="purple")
        self.code_text.tag_configure("builtin", foreground="darkred")
        self.output_text.tag_configure("error", foreground="red")

        self.highlight_syntax()
        self.update_line_numbers()

    def _apply_dark_theme(self):
        self.root.config(bg='#2b2b2b')
        self.button_frame.config(bg='#2b2b2b')
        self.code_frame.config(bg='#2b2b2b')

        self.line_numbers.config(bg='#3c3f41', fg='#888', insertbackground='white')
        self.code_text.config(bg='#3c3f41', fg='#f8f8f2', insertbackground='white')
        self.output_text.config(bg='#3c3f41', fg='#f8f8f2', insertbackground='white')

        self.run_button.config(bg='#3c3f41', fg='white', activebackground='#555')
        self.theme_button.config(bg='#3c3f41', fg='white', activebackground='#555')

        self.output_label.config(bg='#2b2b2b', fg='#f8f8f2')

        self.code_text.tag_configure("keyword", foreground="#66d9ef")
        self.code_text.tag_configure("comment", foreground="#75715e")
        self.code_text.tag_configure("string", foreground="#e6db74")
        self.code_text.tag_configure("number", foreground="#ae81ff")
        self.code_text.tag_configure("builtin", foreground="#a6e22e")
        self.output_text.tag_configure("error", foreground="#f92672")

        self.highlight_syntax()
        self.update_line_numbers()

    def on_key_release(self, event):
        self.root.after(10, self.highlight_syntax)

    def on_modified(self, event):
        self.code_text.edit_modified(False)
        self.highlight_syntax()
        self.update_line_numbers()

    def on_key_press(self, event):
        if self.code_text.tag_ranges(tk.SEL):
            return

        char = event.char
        if not char or char not in '([{\'"':
            return

        if char in '([{':
            closing = {'(': ')', '[': ']', '{': '}'}[char]
            self.auto_close_pair(char, closing)
            return "break"
        elif char in '\'"':
            self.auto_close_pair(char, char)
            return "break"

    def auto_close_pair(self, opening, closing):
        insert_pos = self.code_text.index(tk.INSERT)
        self.code_text.insert(insert_pos, opening + closing)
        self.code_text.mark_set(tk.INSERT, f"{insert_pos}+1c")

    def highlight_syntax(self):
        cursor_pos = self.code_text.index(tk.INSERT)

        for tag in self.code_text.tag_names():
            self.code_text.tag_remove(tag, "1.0", tk.END)

        code = self.code_text.get("1.0", tk.END)

        if PYGMENTS_AVAILABLE:
            self._highlight_with_pygments(code)
        else:
            self._highlight_simple(code)

        self.code_text.mark_set(tk.INSERT, cursor_pos)

    def _highlight_with_pygments(self, code):
        lexer = PythonLexer()
        tokens = list(lex(code, lexer))

        start = "1.0"
        for token_type, value in tokens:
            end = self.code_text.index(f"{start}+{len(value)}c")

            if token_type in Token.Keyword:
                tag = "keyword"
            elif token_type in Token.String:
                tag = "string"
            elif token_type in Token.Comment:
                tag = "comment"
            elif token_type in Token.Number:
                tag = "number"
            elif token_type in Token.Name.Builtin:
                tag = "builtin"
            else:
                tag = None

            if tag:
                self.code_text.tag_add(tag, start, end)
            start = end

    def _highlight_simple(self, code):
        for match in re.finditer(r"#.*", code):
            start = "1.0 + {} chars".format(match.start())
            end = "1.0 + {} chars".format(match.end())
            self.code_text.tag_add("comment", start, end)

        for match in re.finditer(r"(\"\"\"|\'\'\'|\"|\')(.*?)(\1)", code, re.DOTALL):
            start = "1.0 + {} chars".format(match.start())
            end = "1.0 + {} chars".format(match.end())
            self.code_text.tag_add("string", start, end)

        for match in re.finditer(r"\b\d+\b", code):
            start = "1.0 + {} chars".format(match.start())
            end = "1.0 + {} chars".format(match.end())
            self.code_text.tag_add("number", start, end)

        for kw in self.keywords:
            for match in re.finditer(r"\b" + re.escape(kw) + r"\b", code):
                start = "1.0 + {} chars".format(match.start())
                end = "1.0 + {} chars".format(match.end())
                self.code_text.tag_add("keyword", start, end)

        for blt in self.builtins:
            for match in re.finditer(r"\b" + re.escape(blt) + r"\b", code):
                start = "1.0 + {} chars".format(match.start())
                end = "1.0 + {} chars".format(match.end())
                self.code_text.tag_add("builtin", start, end)

    def run_code(self):
        code = self.code_text.get("1.0", tk.END)

        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)

        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()

        try:
            with contextlib.redirect_stdout(stdout_capture), contextlib.redirect_stderr(stderr_capture):
                exec_globals = {"__name__": "__main__"}
                exec(code, exec_globals)
        except Exception:
            traceback.print_exc(file=stderr_capture)

        output = stdout_capture.getvalue()
        error = stderr_capture.getvalue()
        if output:
            self.output_text.insert(tk.END, output)
        if error:
            self.output_text.insert(tk.END, error, "error")

        self.output_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleIDE(root)
    root.mainloop()