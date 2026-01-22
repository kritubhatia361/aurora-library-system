import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import DatabaseManager

PRIMARY = "#2b6777"
SECONDARY = "#52ab98"
BG = "#f2f5f7"
CARD = "#ffffff"
TEXT = "#1f2933"

class AuroraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aurora • Library Manager")
        self.root.geometry("1000x600")
        self.root.configure(bg=BG)

        self.db = DatabaseManager()
        self.setup_style()
        self.build_ui()
        self.load_books()

        self.dark_mode = False

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure(
            "Treeview",
            background="white",
            foreground=TEXT,
            rowheight=28,
            fieldbackground="white",
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 11, "bold"),
            background=PRIMARY,
            foreground="white"
        )
        style.map("Treeview", background=[("selected", SECONDARY)])

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=PRIMARY, height=70)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Aurora Library Manager",
            font=("Segoe UI", 22, "bold"),
            bg=PRIMARY,
            fg="white"
        ).pack(side="left", padx=25, pady=15)

        # Main container
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # Left Card — Add Book (with Dark Mode Toggle)
        left = tk.Frame(main, bg=CARD, bd=0)
        left.pack(side="left", fill="y", padx=(0, 15))

        self.card_title(left, "📘 Add New Book")

        self.title_entry = self.input_field(left, "Book Title")
        self.author_entry = self.input_field(left, "Author Name")
        self.copies_entry = self.input_field(left, "Total Copies")

        tk.Button(
            left,
            text="Add Book",
            bg=PRIMARY,
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            command=self.add_book
        ).pack(pady=20, ipadx=15, ipady=6)

        # Dark Mode Toggle inside the Add Book panel
        tk.Button(
            left,
            text="Toggle Dark Mode",
            bg="#333333",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.toggle_dark_mode
        ).pack(pady=6, ipadx=15, ipady=6)

        # Right Card — Table (with Search Bar above)
        right = tk.Frame(main, bg=CARD)
        right.pack(side="right", fill="both", expand=True)

        self.card_title(right, "Library Collection")

        # Search bar above table
        search_frame = tk.Frame(right, bg=CARD)
        search_frame.pack(fill="x", padx=15, pady=10)

        tk.Label(search_frame, text="Search:", bg=CARD).pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side="left", fill="x", expand=True, padx=5)

        tk.Button(
            search_frame,
            text="Search",
            bg=PRIMARY,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.search_books
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Clear",
            bg=SECONDARY,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.load_books
        ).pack(side="left", padx=5)

        columns = ("ID", "Title", "Author", "Available", "Issued", "Issue Date", "Return Date")
        self.tree = ttk.Treeview(right, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        # Actions
        action = tk.Frame(right, bg=CARD)
        action.pack(pady=10)

        tk.Label(action, text="Issue Date (YYYY-MM-DD)", bg=CARD).grid(row=0, column=0, padx=6)
        self.issue_date_entry = tk.Entry(action)
        self.issue_date_entry.grid(row=0, column=1, padx=6)

        tk.Button(
            action, text="Issue",
            bg=SECONDARY, fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.issue_book
        ).grid(row=0, column=2, padx=10, ipadx=10)

        tk.Button(
            action, text="Return",
            bg="#e53935", fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.return_book
        ).grid(row=0, column=3, padx=10, ipadx=10)

        # Delete Button
        tk.Button(
            action,
            text="Delete",
            bg="#e53935",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            command=self.delete_book
        ).grid(row=0, column=4, padx=10, ipadx=10)

    def card_title(self, parent, text):
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 15, "bold"),
            bg=CARD,
            fg=TEXT
        ).pack(anchor="w", padx=20, pady=(20, 10))

    def input_field(self, parent, label):
        tk.Label(parent, text=label, bg=CARD, fg=TEXT).pack(anchor="w", padx=20)
        entry = tk.Entry(parent)
        entry.pack(fill="x", padx=20, pady=6)
        return entry

    def load_books(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        for book in self.db.get_books():
            available = book[3] - book[4]
            self.tree.insert("", "end", values=(
                book[0], book[1], book[2],
                available, book[4],
                book[5] or "-", book[6] or "-"
            ))

    def search_books(self):
        query = self.search_entry.get().lower()

        for i in self.tree.get_children():
            self.tree.delete(i)

        for book in self.db.get_books():
            if query in book[1].lower() or query in book[2].lower():
                available = book[3] - book[4]
                self.tree.insert("", "end", values=(
                    book[0], book[1], book[2],
                    available, book[4],
                    book[5] or "-", book[6] or "-"
                ))

    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        copies = self.copies_entry.get()

        if not title or not author or not copies.isdigit():
            messagebox.showerror("Error", "Enter valid book details")
            return

        self.db.add_book(title, author, int(copies))
        self.load_books()

        self.title_entry.delete(0, "end")
        self.author_entry.delete(0, "end")
        self.copies_entry.delete(0, "end")

    def issue_book(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book first")
            return

        try:
            issue_date = self.issue_date_entry.get()
            datetime.strptime(issue_date, "%Y-%m-%d")
        except:
            messagebox.showerror("Error", "Invalid date format")
            return

        book_id = self.tree.item(selected)["values"][0]
        self.db.issue_book(book_id, issue_date)
        self.load_books()

    def return_book(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book first")
            return

        book_id = self.tree.item(selected)["values"][0]
        self.db.return_book(book_id)
        self.load_books()

    def delete_book(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book first")
            return

        book_id = self.tree.item(selected)["values"][0]
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this book?")
        if confirm:
            self.db.delete_book(book_id)
            self.load_books()

    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode

        if self.dark_mode:
            self.root.configure(bg="#0f1417")
        else:
            self.root.configure(bg=BG)

if __name__ == "__main__":
    root = tk.Tk()
    app = AuroraApp(root)
    root.mainloop()
