import tkinter as tk
from tkinter import messagebox
import mysql.connector
import os
cart = []
total_amount = 0
total_qty = 0
def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="RuPa307#",
            database="bill"
        )
        print("Connected to DB")
        return conn
    except Exception as e:
        print("Connection Error:", e)

login_win = tk.Tk()
login_win.title("Admin Login")
login_win.geometry("300x200")

tk.Label(login_win, text="Username").pack(pady=5)
user = tk.Entry(login_win)
user.pack(pady=5)

tk.Label(login_win, text="Password").pack(pady=5)
pwd = tk.Entry(login_win, show="*")
pwd.pack(pady=5)

def open_billing():
    login_win.destroy()

    global root, bill_box, selected_item, price, quantity

    root = tk.Tk()
    root.title("Billing Software")
    root.geometry("600x650")
    items = {
        "Rice": 50,
        "Milk": 30,
        "Bread": 25,
        "Eggs": 10,
        "Sugar": 45
    }

    selected_item = tk.StringVar(value="Select Item")
    price = tk.IntVar()
    quantity = tk.StringVar(value="Select Qty")

    qty_options = [str(i) for i in range(1, 21)]

    def select_item(*args):
        item = selected_item.get()
        if item in items:
            price.set(items[item])

    def add_item():
        global total_amount, total_qty, cart
        name = selected_item.get()
        pr = price.get()
        qty_text = quantity.get()

        if name == "Select Item" or pr == 0 or qty_text == "Select Qty":
            messagebox.showerror("Error", "Select all details")
            return

        qty = int(qty_text)
        total = pr * qty

        cart.append(f"{name}-{qty}")
        total_amount += total
        total_qty += qty

        line = f"{name:<12}{qty:<8}₹{total:<8}\n"
        bill_box.insert(tk.END, line)

        clear_fields()

    def total_bill():
        global total_amount, total_qty, cart

        if not cart:
            messagebox.showerror("Error", "No items added")
            return

        bill_box.insert(tk.END, "\nTotal = ₹" + str(total_amount) + "\n")

        items_str = ", ".join(cart)

        print("DEBUG:", items_str, total_qty, total_amount)

        try:
            conn = connect_db()
            cursor = conn.cursor()

            query = "INSERT INTO bills (items, quantity, total) VALUES (%s, %s, %s)"
            cursor.execute(query, (items_str, total_qty, total_amount))

            conn.commit()

            print("STORED IN DB SUCCESSFULLY")

            cursor.close()
            conn.close()

        except Exception as e:
            print("DB ERROR:", e)

    def clear_fields():
        selected_item.set("Select Item")
        price.set(0)
        quantity.set("Select Qty")

    def clear_bill():
        global cart, total_amount, total_qty

        bill_box.delete("1.0", tk.END)
        cart = []
        total_amount = 0
        total_qty = 0

    def print_bill():
        content = bill_box.get("1.0", tk.END)

        if content.strip() == "":
            messagebox.showerror("Error", "Bill empty")
            return

        with open("bill.txt", "w", encoding="utf-8") as f:
            f.write(content)

        try:
            os.startfile("bill.txt", "print")
        except:
            messagebox.showinfo("Saved", "Saved as bill.txt")
    frame_top = tk.Frame(root, bg="#4CAF50", pady=10)
    frame_top.pack(fill="x")

    tk.Label(frame_top, text="Billing Software",
             font=("Arial", 20, "bold"),
             bg="#4CAF50", fg="white").pack()

    frame_form = tk.Frame(root, padx=30, pady=20)
    frame_form.pack()

    tk.Label(frame_form, text="Item").grid(row=0, column=0, pady=10)
    tk.OptionMenu(frame_form, selected_item, *items.keys(),
                  command=select_item).grid(row=0, column=1, ipadx=50)

    tk.Label(frame_form, text="Price").grid(row=1, column=0, pady=10)
    tk.Entry(frame_form, textvariable=price,
             state="readonly").grid(row=1, column=1)

    tk.Label(frame_form, text="Quantity").grid(row=2, column=0, pady=10)
    tk.OptionMenu(frame_form, quantity, *qty_options)\
        .grid(row=2, column=1, ipadx=50)

    frame_btn = tk.Frame(root, pady=15)
    frame_btn.pack()

    tk.Button(frame_btn, text="Add Item", width=12, bg="green", fg="white",
              command=add_item).grid(row=0, column=0, padx=8)

    tk.Button(frame_btn, text="Total", width=12,
              command=total_bill).grid(row=0, column=1, padx=8)

    tk.Button(frame_btn, text="Clear", width=12,
              command=clear_bill).grid(row=0, column=2, padx=8)

    tk.Button(frame_btn, text="Print", width=12,
              command=print_bill).grid(row=0, column=3, padx=8)

    bill_box = tk.Text(root, height=15, width=65,
                       font=("Courier New", 11))
    bill_box.pack(pady=15)

    bill_box.insert(tk.END, "Item        Qty     Price\n")
    bill_box.insert(tk.END, "-"*35 + "\n")

    root.mainloop()
def login():
    if user.get() == "admin" and pwd.get() == "1234":
        open_billing()
    else:
        messagebox.showerror("Error", "Invalid Login")

tk.Button(login_win, text="Login", command=login).pack(pady=10)

login_win.mainloop()
