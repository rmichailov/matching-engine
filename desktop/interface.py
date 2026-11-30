"""Local desktop interface for the C++ order session."""

import re
import subprocess
import sys
import tkinter as tk
from decimal import Decimal
from tkinter import messagebox, ttk


BACKGROUND = "#101722"
PANEL = "#182333"
TEXT = "#edf3fc"
MUTED = "#aabbd0"
GREEN = "#6ee7b7"
RED = "#fda4af"
LIMIT = 2_147_483_647


class OrderWindow:
    def __init__(self, root, process):
        self.root = root
        self.process = process
        self.side = tk.StringVar(value="buy")
        self.price = tk.StringVar()
        self.quantity = tk.StringVar()
        self.status = tk.StringVar(value="Enter a limit order to start.")
        self.quote = tk.StringVar()
        self.books = {}

        root.title("Matching Engine")
        root.geometry("1020x680")
        root.minsize(800, 590)
        root.configure(background=BACKGROUND)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("TLabel", background=BACKGROUND, foreground=TEXT, font=("TkDefaultFont", 11))
        style.configure("Title.TLabel", font=("TkDefaultFont", 25, "bold"))
        style.configure("Section.TLabel", font=("TkDefaultFont", 13, "bold"))
        style.configure("Muted.TLabel", foreground=MUTED)
        style.configure("TRadiobutton", background=BACKGROUND, foreground=TEXT, padding=4)
        style.map("TRadiobutton", background=[("active", PANEL)])
        style.configure("TEntry", fieldbackground=PANEL, foreground=TEXT, insertcolor=TEXT, padding=7)
        style.configure("TButton", padding=(12, 8), background=PANEL, foreground=TEXT)
        style.map("TButton", background=[("active", "#30435d")], foreground=[("disabled", MUTED)])
        style.configure("Accent.TButton", background="#77c9ff", foreground=BACKGROUND)
        style.map("Accent.TButton", background=[("active", "#afdfff")])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=28)
        style.configure("Treeview.Heading", background="#233349", foreground=TEXT, padding=6)
        style.map("Treeview", background=[("selected", "#365579")])

        page = ttk.Frame(root, padding=20)
        page.pack(fill="both", expand=True)
        ttk.Label(page, text="Matching Engine", style="Title.TLabel").pack(anchor="w")
        ttk.Label(page, textvariable=self.quote, style="Muted.TLabel").pack(anchor="w", pady=(6, 18))

        ticket = ttk.Frame(page)
        ticket.pack(fill="x")
        ttk.Label(ticket, text="Limit order", style="Section.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        for column, (label, side) in enumerate((("Buy / Bid", "buy"), ("Sell / Ask", "sell"))):
            ttk.Radiobutton(ticket, text=label, value=side, variable=self.side).grid(row=1, column=column, sticky="w")

        ttk.Label(ticket, text="Price ($)").grid(row=0, column=2, padx=8, sticky="w")
        ttk.Label(ticket, text="Quantity (units)").grid(row=0, column=3, padx=8, sticky="w")
        price_entry = ttk.Entry(ticket, textvariable=self.price, width=15)
        price_entry.grid(row=1, column=2, padx=8)
        quantity_entry = ttk.Entry(ticket, textvariable=self.quantity, width=15)
        quantity_entry.grid(row=1, column=3, padx=8)
        self.submit_button = ttk.Button(ticket, text="Submit order", style="Accent.TButton", command=self.submit)
        self.submit_button.grid(row=1, column=4, padx=(8, 0))
        for entry in (price_entry, quantity_entry):
            entry.bind("<Return>", self.submit)
        price_entry.focus_set()
        ttk.Label(page, textvariable=self.status, style="Muted.TLabel").pack(anchor="w", pady=(8, 15))

        book = ttk.Frame(page)
        book.pack(fill="both", expand=True)
        book.rowconfigure(0, weight=1)
        for column, (side, title, color) in enumerate((("buy", "Bids", GREEN), ("sell", "Asks", RED))):
            book.columnconfigure(column, weight=1, uniform="book")
            panel = ttk.Frame(book)
            panel.grid(row=0, column=column, sticky="nsew", padx=(0, 8) if column == 0 else (8, 0))
            tree = self.make_table(panel, title, ("Order ID", "Price ($)", "Open quantity"), 5)
            tree.tag_configure(side, foreground=color)
            tree.bind("<<TreeviewSelect>>", self.selection_changed)
            self.books[side] = tree

        self.cancel_button = ttk.Button(page, text="Cancel selected order", command=self.cancel, state="disabled")
        self.cancel_button.pack(anchor="w", pady=(8, 12))
        self.trades = self.make_table(page, "Recent trades", ("Buy order", "Sell order", "Price ($)", "Quantity"), 4)
        self.render_book([])

    @staticmethod
    def make_table(parent, title, columns, height):
        ttk.Label(parent, text=title, style="Section.TLabel").pack(anchor="w", pady=(0, 5))
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True)
        tree = ttk.Treeview(container, columns=columns, show="headings", height=height, selectmode="browse")
        for column in columns:
            tree.heading(column, text=column, anchor="e")
            tree.column(column, width=105, minwidth=70, anchor="e")
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True)
        return tree

    def selection_changed(self, event):
        if event.widget.selection():
            for tree in self.books.values():
                if tree is not event.widget:
                    tree.selection_remove(*tree.selection())
        self.cancel_button.state(
            ["!disabled"] if any(tree.selection() for tree in self.books.values()) else ["disabled"]
        )

    def submit(self, _event=None):
        if self.submit_button.instate(["disabled"]):
            return
        price, quantity = self.price.get().strip(), self.quantity.get().strip()
        if not re.fullmatch(r"[0-9]{1,8}(\.[0-9]{1,2})?", price):
            self.status.set("Enter a positive price with up to two decimal places, such as 100.25.")
            return
        cents = int(Decimal(price) * 100)
        if not 0 < cents <= LIMIT:
            self.status.set("Price must be between $0.01 and $21,474,836.47.")
            return
        if not re.fullmatch(r"[0-9]{1,10}", quantity) or not 0 < int(quantity) <= LIMIT:
            self.status.set("Quantity must be a whole number from 1 to 2,147,483,647.")
            return
        self.send(f"submit {self.side.get()} {cents} {quantity}")

    def cancel(self):
        for tree in self.books.values():
            if tree.selection():
                self.send(f"cancel {tree.selection()[0]}")
                return

    def send(self, command):
        orders = []
        trades = []
        status = ""
        try:
            self.process.stdin.write(command + "\n")
            self.process.stdin.flush()
            for line in self.process.stdout:
                kind, _, data = line.strip().partition(" ")
                if kind == "error":
                    self.status.set(data)
                    return
                if kind == "end":
                    break
                fields = data.split()
                if kind == "order":
                    orders.append(fields)
                elif kind == "trade":
                    trades.append(fields)
                elif kind == "accepted":
                    order_id, remaining = fields
                    detail = f"{remaining} units open" if int(remaining) else "fully filled"
                    status = f"Order #{order_id} accepted · {detail}"
                elif kind == "cancelled":
                    status = f"Order #{data} cancelled."
            else:
                raise EOFError
        except (OSError, EOFError):
            self.status.set("The matching engine stopped. Relaunch the app to start a new session.")
            self.submit_button.state(["disabled"])
            self.cancel_button.state(["disabled"])
            return

        self.render_book(orders)
        for trade in trades:
            self.trades.insert("", 0, values=trade)
        self.trades.delete(*self.trades.get_children()[100:])
        if trades:
            status += f" · {len(trades)} execution" + ("s" if len(trades) != 1 else "")
        self.status.set(status)

    def render_book(self, orders):
        best = {}
        for side, tree in self.books.items():
            rows = [row for row in orders if row[1] == side]
            direction = -1 if side == "buy" else 1
            rows.sort(key=lambda row: (direction * Decimal(row[2]), int(row[0])))
            tree.delete(*tree.get_children())
            for order_id, _, price, quantity in rows:
                tree.insert("", "end", iid=order_id, values=(order_id, price, quantity), tags=(side,))
            best[side] = Decimal(rows[0][2]) if rows else None

        bid, ask = best["buy"], best["sell"]
        spread = ask - bid if bid is not None and ask is not None else None
        quotes = (("Best bid", bid), ("Best ask", ask), ("Spread", spread))
        self.quote.set("     ".join(
            f"{label}  " + (f"${value:,.2f}" if value is not None else "—")
            for label, value in quotes
        ))
        self.cancel_button.state(["disabled"])


def main():
    root = tk.Tk()
    try:
        process = subprocess.Popen(
            [sys.argv[1]], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
        )
    except OSError as error:
        messagebox.showerror("Matching Engine", f"Could not start the engine.\n{error}", parent=root)
        root.destroy()
        return 1

    try:
        OrderWindow(root, process)
        root.mainloop()
    finally:
        process.stdin.close()
        process.stdout.close()
        process.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
