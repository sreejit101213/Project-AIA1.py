import tkinter as tk
from tkinter import messagebox
import json, os, hashlib

DATA_FILE = "accounts.json"

# --- Security ---
def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()

# --- Load / Save ---
def load_accounts():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_accounts(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

accounts = load_accounts()
current_user = None
login_attempts = 0

# --- Window ---
root = tk.Tk()
root.title("Secure ATM")
root.geometry("420x550")
root.configure(bg="#1e1e2f")

# --- Frames ---
login_frame = tk.Frame(root, bg="#1e1e2f")
register_frame = tk.Frame(root, bg="#1e1e2f")
menu_frame = tk.Frame(root, bg="#1e1e2f")
history_frame = tk.Frame(root, bg="#1e1e2f")

def clear_frames():
    for f in (login_frame, register_frame, menu_frame, history_frame):
        f.pack_forget()

# --- Navigation ---
def show_login():
    clear_frames()
    login_frame.pack(fill="both", expand=True)

def show_register():
    clear_frames()
    register_frame.pack(fill="both", expand=True)

def show_menu():
    clear_frames()
    menu_frame.pack(fill="both", expand=True)
    update_balance()

def show_history():
    clear_frames()
    history_frame.pack(fill="both", expand=True)

    history_box.delete(0, tk.END)
    for item in accounts[current_user]["history"]:
        history_box.insert(tk.END, item)

# --- Account Logic ---
def register():
    user = reg_user.get()
    pin = reg_pin.get()

    if user in accounts:
        messagebox.showerror("Error", "User exists")
        return

    if len(pin) != 4 or not pin.isdigit():
        messagebox.showerror("Error", "PIN must be 4 digits")
        return

    accounts[user] = {
        "pin": hash_pin(pin),
        "balance": 0,
        "history": []
    }

    save_accounts(accounts)
    messagebox.showinfo("Success", "Account created")
    show_login()

def login():
    global current_user, login_attempts

    user = log_user.get()
    pin = log_pin.get()

    if user in accounts and accounts[user]["pin"] == hash_pin(pin):
        current_user = user
        login_attempts = 0
        show_menu()
    else:
        login_attempts += 1
        messagebox.showerror("Error", f"Wrong PIN ({login_attempts}/3)")

        if login_attempts >= 3:
            messagebox.showerror("LOCKED", "Too many attempts")
            root.destroy()

def update_balance():
    bal = accounts[current_user]["balance"]
    balance_label.config(text=f"Balance: ${bal:.2f}")

def deposit():
    try:
        amt = float(amount_entry.get())
        if amt <= 0:
            raise ValueError

        accounts[current_user]["balance"] += amt
        accounts[current_user]["history"].append(f"Deposited ${amt}")
        save_accounts(accounts)

        update_balance()
        messagebox.showinfo("Success", f"Deposited ${amt}")
    except:
        messagebox.showerror("Error", "Invalid amount")

    amount_entry.delete(0, tk.END)

def withdraw():
    try:
        amt = float(amount_entry.get())
        bal = accounts[current_user]["balance"]

        if amt <= 0 or amt > bal:
            raise ValueError

        accounts[current_user]["balance"] -= amt
        accounts[current_user]["history"].append(f"Withdrew ${amt}")
        save_accounts(accounts)

        update_balance()
        messagebox.showinfo("Success", f"Withdrew ${amt}")
    except:
        messagebox.showerror("Error", "Invalid / insufficient funds")

    amount_entry.delete(0, tk.END)

def logout():
    show_login()

# --- LOGIN UI ---
tk.Label(login_frame, text="Secure ATM Login",
         font=("Segoe UI", 20, "bold"),
         bg="#1e1e2f", fg="white").pack(pady=20)

log_user = tk.Entry(login_frame)
log_user.pack(pady=5)
log_user.insert(0, "Username")

log_pin = tk.Entry(login_frame, show="*")
log_pin.pack(pady=5)
log_pin.insert(0, "PIN")

tk.Button(login_frame, text="Login",
          bg="#4CAF50", fg="white",
          command=login).pack(pady=10)

tk.Button(login_frame, text="Register",
          bg="#2196F3", fg="white",
          command=show_register).pack()

# --- REGISTER UI ---
tk.Label(register_frame, text="Create Account",
         font=("Segoe UI", 20, "bold"),
         bg="#1e1e2f", fg="white").pack(pady=20)

reg_user = tk.Entry(register_frame)
reg_user.pack(pady=5)
reg_user.insert(0, "Username")

reg_pin = tk.Entry(register_frame, show="*")
reg_pin.pack(pady=5)
reg_pin.insert(0, "4-digit PIN")

tk.Button(register_frame, text="Create",
          bg="#4CAF50", fg="white",
          command=register).pack(pady=10)

tk.Button(register_frame, text="Back",
          command=show_login).pack()

# --- MENU UI ---
tk.Label(menu_frame, text="ATM Menu",
         font=("Segoe UI", 20, "bold"),
         bg="#1e1e2f", fg="white").pack(pady=20)

balance_label = tk.Label(menu_frame, text="Balance: $0",
                         font=("Segoe UI", 14),
                         bg="#1e1e2f", fg="#aaa")
balance_label.pack(pady=10)

amount_entry = tk.Entry(menu_frame)
amount_entry.pack(pady=10)

tk.Button(menu_frame, text="Deposit",
          bg="#2196F3", fg="white",
          command=deposit).pack(pady=5)

tk.Button(menu_frame, text="Withdraw",
          bg="#f44336", fg="white",
          command=withdraw).pack(pady=5)

tk.Button(menu_frame, text="Transaction History",
          bg="#9C27B0", fg="white",
          command=show_history).pack(pady=5)

tk.Button(menu_frame, text="Logout",
          bg="#777", fg="white",
          command=logout).pack(pady=20)

# --- HISTORY UI ---
tk.Label(history_frame, text="Transaction History",
         font=("Segoe UI", 18, "bold"),
         bg="#1e1e2f", fg="white").pack(pady=20)

history_box = tk.Listbox(history_frame, width=40)
history_box.pack(pady=10)

tk.Button(history_frame, text="Back",
          command=show_menu).pack()

# --- Start ---
show_login()
root.mainloop()