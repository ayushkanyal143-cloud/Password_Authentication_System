"""
Password Authentication and Account Lockout System
Educational desktop app: SHA-256 hashing, random salts, lockout after 3 failures.
"""

import hashlib
import hmac
import json
import os
import secrets
import tkinter as tk
from tkinter import messagebox


# JSON database stored next to this script so the app works from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")

# Account is locked immediately after this many incorrect passwords
MAX_FAILED_ATTEMPTS = 3

# GUI colours
BG = "#0f172a"
PANEL = "#1e293b"
ACCENT = "#0ea5e9"
ACCENT_HOVER = "#38bdf8"
SUCCESS = "#22c55e"
DANGER = "#ef4444"
TEXT = "#f8fafc"
MUTED = "#94a3b8"
ENTRY_BG = "#0b1220"
ENTRY_FG = "#f8fafc"


# ---------------------------------------------------------------------------
# JSON database
# ---------------------------------------------------------------------------

def load_users():
    """Load the user database. Create users.json if it is missing."""
    if not os.path.exists(USERS_FILE):
        save_users({})
        return {}

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            content = file.read().strip()
            if not content:
                return {}
            data = json.loads(content)
            if not isinstance(data, dict):
                messagebox.showerror(
                    "Database Error",
                    "users.json is invalid. Starting with an empty database.",
                )
                return {}
            return data
    except json.JSONDecodeError:
        messagebox.showerror(
            "Database Error",
            "users.json is corrupted. Starting with an empty database.",
        )
        return {}
    except OSError:
        messagebox.showerror(
            "Database Error",
            "Could not read users.json. Starting with an empty database.",
        )
        return {}


def save_users(users):
    """Write the user database to disk so lockout and hashes persist."""
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump(users, file, indent=4)
        return True
    except OSError:
        messagebox.showerror("Database Error", "Could not save users.json.")
        return False


# ---------------------------------------------------------------------------
# Password hashing (SHA-256 + cryptographically secure salt)
# ---------------------------------------------------------------------------

def generate_salt():
    """Create a unique 16-byte salt as a hex string (32 characters)."""
    return secrets.token_hex(16)


def hash_password(password, salt):
    """Hash salt + password with SHA-256. Never store the plaintext password."""
    combined = (salt + password).encode("utf-8")
    return hashlib.sha256(combined).hexdigest()


def verify_password(password, salt, stored_hash):
    """Compare hashes in constant time to avoid leaking timing information."""
    calculated_hash = hash_password(password, salt)
    return hmac.compare_digest(calculated_hash, stored_hash)


# ---------------------------------------------------------------------------
# Registration, authentication, and demo unlock
# ---------------------------------------------------------------------------

def register_user(username, password):
    """Create a new user with a random salt, SHA-256 hash, and unlocked status."""
    users = load_users()
    if username in users:
        return False, "Username already exists."

    salt = generate_salt()
    password_hash = hash_password(password, salt)
    users[username] = {
        "salt": salt,
        "password_hash": password_hash,
        "failed_attempts": 0,
        "locked": False,
    }
    if not save_users(users):
        return False, "Could not save user data."
    return True, "User registered successfully!"


def authenticate_user(username, password):
    """
    Verify credentials and track failed attempts.
    Locked accounts stay locked even if the correct password is entered.
    Lock status is saved to JSON so it survives application restarts.
    """
    users = load_users()

    if username not in users:
        return False, "Authentication failed. Invalid username or password."

    user = users[username]

    # Persistent lock: a correct password must not bypass lockout
    if user.get("locked", False):
        return False, "Account Locked — Access Denied."

    salt = user.get("salt", "")
    stored_hash = user.get("password_hash", "")

    if verify_password(password, salt, stored_hash):
        user["failed_attempts"] = 0
        user["locked"] = False
        save_users(users)
        return True, "AUTHENTICATION SUCCESSFUL"

    # Incorrect password: increment attempts and lock after exactly 3 failures
    failed_attempts = int(user.get("failed_attempts", 0)) + 1
    user["failed_attempts"] = failed_attempts

    if failed_attempts >= MAX_FAILED_ATTEMPTS:
        user["locked"] = True
        save_users(users)
        return False, "ACCOUNT LOCKED\nToo many failed login attempts."

    remaining = MAX_FAILED_ATTEMPTS - failed_attempts
    save_users(users)
    return False, f"Incorrect password. {remaining} attempt{'s' if remaining != 1 else ''} remaining."


def unlock_account(username):
    """
    Classroom demonstration only.
    A real production system would require administrator authentication
    or verified password-recovery checks before unlocking an account.
    """
    users = load_users()
    if username not in users:
        return False, "User not found."

    users[username]["failed_attempts"] = 0
    users[username]["locked"] = False
    if not save_users(users):
        return False, "Could not save user data."
    return True, "Account unlocked successfully for demonstration."


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------

class AuthApp:
    """Tkinter desktop UI: login, register, dashboard, and demo unlock."""

    def __init__(self, root):
        self.root = root
        self.root.title("Secure Authentication System")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        window_width = 600
        window_height = 520
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.current_user = None
        self.show_login_password = tk.BooleanVar(value=False)
        self.show_register_password = tk.BooleanVar(value=False)

        self.container = tk.Frame(self.root, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for FrameClass in (LoginFrame, RegisterFrame, DashboardFrame, UnlockFrame):
            frame = FrameClass(self.container, self)
            self.frames[FrameClass] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_frame(LoginFrame)

    def show_frame(self, frame_class):
        """Switch the visible screen."""
        frame = self.frames[frame_class]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

    def logout(self):
        """End the authenticated session and return to login with fields cleared."""
        self.current_user = None
        self.frames[LoginFrame].clear_fields()
        self.show_frame(LoginFrame)


class StyledButton(tk.Button):
    def __init__(self, parent, text, command, bg=ACCENT, width=22):
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg="#0f172a",
            activebackground=ACCENT_HOVER,
            activeforeground="#0f172a",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            cursor="hand2",
            width=width,
            pady=8,
            bd=0,
        )


class LoginFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        tk.Label(
            self,
            text="Secure Authentication System",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(28, 4))

        tk.Label(
            self,
            text="Password Authentication & Account Lockout",
            font=("Segoe UI", 10),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(0, 18))

        card = tk.Frame(self, bg=PANEL, padx=36, pady=28)
        card.pack(padx=50)

        tk.Label(
            card,
            text="SECURE LOGIN",
            font=("Segoe UI", 14, "bold"),
            bg=PANEL,
            fg=ACCENT,
        ).pack(pady=(0, 16))

        tk.Label(card, text="Username:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.username_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
        )
        self.username_entry.pack(pady=(4, 12), ipady=6)

        tk.Label(card, text="Password:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.password_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
            show="*",
        )
        self.password_entry.pack(pady=(4, 6), ipady=6)

        tk.Checkbutton(
            card,
            text="Show Password",
            variable=controller.show_login_password,
            command=self.toggle_password,
            bg=PANEL,
            fg=MUTED,
            selectcolor=PANEL,
            activebackground=PANEL,
            activeforeground=TEXT,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 14))

        StyledButton(card, "LOGIN", self.login).pack(pady=4)
        StyledButton(card, "CREATE ACCOUNT", self.go_register, bg="#38bdf8").pack(pady=4)
        StyledButton(card, "DEMO UNLOCK", self.go_unlock, bg="#94a3b8").pack(pady=4)

        self.password_entry.bind("<Return>", lambda _event: self.login())
        self.username_entry.bind("<Return>", lambda _event: self.password_entry.focus_set())

    def on_show(self):
        self.username_entry.focus_set()

    def toggle_password(self):
        self.password_entry.config(show="" if self.controller.show_login_password.get() else "*")

    def clear_fields(self):
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.controller.show_login_password.set(False)
        self.password_entry.config(show="*")

    def go_register(self):
        self.controller.show_frame(RegisterFrame)

    def go_unlock(self):
        self.controller.show_frame(UnlockFrame)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username:
            messagebox.showerror("Validation Error", "Username cannot be empty.")
            return
        if not password:
            messagebox.showerror("Validation Error", "Password cannot be empty.")
            return

        success, message = authenticate_user(username, password)
        if success:
            self.controller.current_user = username
            self.password_entry.delete(0, tk.END)
            self.controller.show_frame(DashboardFrame)
        else:
            if "ACCOUNT LOCKED" in message:
                messagebox.showerror("ACCOUNT LOCKED", message)
            elif "Access Denied" in message:
                messagebox.showerror("Account Locked", message)
            else:
                messagebox.showerror("Login Failed", message)


class RegisterFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        tk.Label(
            self,
            text="Create Account",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(24, 4))

        tk.Label(
            self,
            text="Passwords are salted and hashed with SHA-256",
            font=("Segoe UI", 10),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(0, 14))

        card = tk.Frame(self, bg=PANEL, padx=36, pady=22)
        card.pack(padx=50)

        tk.Label(card, text="Username:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.username_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
        )
        self.username_entry.pack(pady=(4, 10), ipady=6)

        tk.Label(card, text="Password:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.password_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
            show="*",
        )
        self.password_entry.pack(pady=(4, 10), ipady=6)

        tk.Label(card, text="Confirm Password:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.confirm_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
            show="*",
        )
        self.confirm_entry.pack(pady=(4, 6), ipady=6)

        tk.Checkbutton(
            card,
            text="Show Password",
            variable=controller.show_register_password,
            command=self.toggle_password,
            bg=PANEL,
            fg=MUTED,
            selectcolor=PANEL,
            activebackground=PANEL,
            activeforeground=TEXT,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(0, 12))

        StyledButton(card, "REGISTER", self.register).pack(pady=4)
        StyledButton(card, "BACK TO LOGIN", self.go_login, bg="#94a3b8").pack(pady=4)

    def on_show(self):
        self.username_entry.focus_set()

    def toggle_password(self):
        show = "" if self.controller.show_register_password.get() else "*"
        self.password_entry.config(show=show)
        self.confirm_entry.config(show=show)

    def clear_fields(self):
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_entry.delete(0, tk.END)
        self.controller.show_register_password.set(False)
        self.toggle_password()

    def go_login(self):
        self.clear_fields()
        self.controller.show_frame(LoginFrame)

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not username:
            messagebox.showerror("Validation Error", "Username cannot be empty.")
            return
        if not password:
            messagebox.showerror("Validation Error", "Password cannot be empty.")
            return
        if password != confirm:
            messagebox.showerror("Validation Error", "Passwords do not match.")
            return

        success, message = register_user(username, password)
        if success:
            messagebox.showinfo("Registration", message)
            self.clear_fields()
            self.controller.show_frame(LoginFrame)
        else:
            messagebox.showerror("Registration Failed", message)


class DashboardFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        card = tk.Frame(self, bg=PANEL, padx=40, pady=36)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="================================", font=("Consolas", 11), bg=PANEL, fg=MUTED).pack()
        tk.Label(
            card,
            text="AUTHENTICATION SUCCESSFUL",
            font=("Segoe UI", 14, "bold"),
            bg=PANEL,
            fg=SUCCESS,
        ).pack(pady=(16, 18))

        self.welcome_label = tk.Label(
            card,
            text="Welcome!",
            font=("Segoe UI", 13, "bold"),
            bg=PANEL,
            fg=TEXT,
        )
        self.welcome_label.pack(pady=(0, 10))

        tk.Label(
            card,
            text="Your identity has been successfully\nauthenticated.",
            font=("Segoe UI", 10),
            bg=PANEL,
            fg=MUTED,
            justify="center",
        ).pack(pady=(0, 12))

        tk.Label(
            card,
            text="Account Status: SECURE",
            font=("Segoe UI", 11, "bold"),
            bg=PANEL,
            fg=SUCCESS,
        ).pack(pady=(0, 20))

        StyledButton(card, "LOGOUT", controller.logout).pack()
        tk.Label(card, text="================================", font=("Consolas", 11), bg=PANEL, fg=MUTED).pack(pady=(18, 0))

    def on_show(self):
        username = self.controller.current_user or "user"
        self.welcome_label.config(text=f"Welcome, {username}!")


class UnlockFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        tk.Label(
            self,
            text="Demo Unlock Account",
            font=("Segoe UI", 18, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(pady=(36, 8))

        tk.Label(
            self,
            text="DEMONSTRATION FEATURE ONLY",
            font=("Segoe UI", 11, "bold"),
            bg=BG,
            fg=DANGER,
        ).pack(pady=(0, 6))

        tk.Label(
            self,
            text="In a real system this would require admin or recovery verification.",
            font=("Segoe UI", 9),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(0, 18))

        card = tk.Frame(self, bg=PANEL, padx=36, pady=28)
        card.pack(padx=50)

        tk.Label(card, text="Username:", font=("Segoe UI", 10), bg=PANEL, fg=TEXT).pack(anchor="w")
        self.username_entry = tk.Entry(
            card,
            font=("Segoe UI", 11),
            bg=ENTRY_BG,
            fg=ENTRY_FG,
            insertbackground=TEXT,
            relief="flat",
            width=32,
        )
        self.username_entry.pack(pady=(4, 18), ipady=6)

        StyledButton(card, "UNLOCK ACCOUNT", self.unlock).pack(pady=4)
        StyledButton(card, "BACK", self.go_back, bg="#94a3b8").pack(pady=4)

    def on_show(self):
        self.username_entry.delete(0, tk.END)
        self.username_entry.focus_set()

    def go_back(self):
        self.username_entry.delete(0, tk.END)
        self.controller.show_frame(LoginFrame)

    def unlock(self):
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showerror("Validation Error", "Username cannot be empty.")
            return

        success, message = unlock_account(username)
        if success:
            messagebox.showinfo("Demo Unlock", message)
            self.go_back()
        else:
            messagebox.showerror("Demo Unlock", message)


def main():
    load_users()
    root = tk.Tk()
    AuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
