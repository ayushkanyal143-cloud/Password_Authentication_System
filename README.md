# 🔐 Secure Password Authentication & Account Lockout System

A Python-based desktop authentication system that demonstrates secure password handling using **SHA-256 hashing, cryptographically secure random salts, secure hash comparison, and account lockout after repeated failed login attempts**.

The application provides a graphical user interface using **Tkinter** and stores user authentication information in a local **JSON database**.

---

## 📌 Project Overview

The main objective of this project is to demonstrate important concepts of **password security and user authentication**.

Instead of storing plaintext passwords, the system:

1. Generates a unique random salt for every user.
2. Combines the salt with the user's password.
3. Hashes the result using SHA-256.
4. Stores only the salt and password hash.
5. Recalculates the hash during login for password verification.
6. Locks an account after **3 incorrect password attempts**.

The lock status is stored persistently, so restarting the application does not automatically unlock the account.

---

## ✨ Features

- 🔐 Secure user registration
- 🔑 Username and password authentication
- 🧂 Cryptographically secure random salt generation
- #️⃣ SHA-256 password hashing
- 🛡️ Secure hash comparison using `hmac.compare_digest()`
- 🚫 Account lockout after 3 failed login attempts
- 💾 Persistent account lock status
- 👁️ Show/Hide password functionality
- 🖥️ User-friendly Tkinter GUI
- 📊 Successful authentication dashboard
- 🔓 Demo account unlock functionality
- ⚠️ Input and database error handling

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Tkinter | Desktop graphical user interface |
| hashlib | SHA-256 password hashing |
| secrets | Cryptographically secure salt generation |
| hmac | Secure hash comparison |
| JSON | Local user data storage |
| os | File and path handling |

No external Python packages are required.

---

## 🔒 Password Security

### Salt Generation

Each user receives a unique random salt using:

```python
secrets.token_hex(16)
```

This generates **16 random bytes**, represented as a 32-character hexadecimal string.

The salt helps prevent identical passwords from producing identical stored hashes when different salts are used.

---

### SHA-256 Password Hashing

The password and salt are combined before hashing:

```python
combined = (salt + password).encode("utf-8")
password_hash = hashlib.sha256(combined).hexdigest()
```

The process is:

```text
Random Salt
     +
Password
     ↓
UTF-8 Encoding
     ↓
SHA-256
     ↓
256-bit Hash
     ↓
Stored in users.json
```

The plaintext password is **not stored**.

---

### Password Verification

During login:

```text
Entered Password
       +
Stored Salt
       ↓
    SHA-256
       ↓
Calculated Hash
       ↓
Compare with Stored Hash
       ↓
   Match?
   /    \
 Yes     No
  ↓       ↓
Login   Failed Attempt
```

The system uses:

```python
hmac.compare_digest(calculated_hash, stored_hash)
```

instead of a normal string comparison for security-sensitive hash comparison.

---

## 🚫 Account Lockout

The maximum number of failed login attempts is:

```python
MAX_FAILED_ATTEMPTS = 3
```

The process is:

```text
Login Attempt
     ↓
Check Account Status
     ↓
Already Locked?
   /       \
 Yes        No
  ↓          ↓
Deny      Verify Password
Access       ↓
          Correct?
          /     \
        Yes      No
         ↓        ↓
      Success   Failed Attempts + 1
                    ↓
              Attempts >= 3?
                /       \
              Yes        No
               ↓          ↓
          Lock Account   Retry
```

Once an account is locked, entering the correct password will not bypass the lock.

The lock status is stored in the JSON database, so the account remains locked even after restarting the application.

---

## 📂 Project Structure

```text
Password-Authentication-System/
│
├── main.py
├── users.json
└── README.md
```

> The Python source filename may be different depending on how the project is saved.

### `main.py`

Contains the complete application including:

- Registration
- Authentication
- Password hashing
- Password verification
- Account lockout
- GUI
- Demo unlock functionality

### `users.json`

Acts as the local database.

A user record follows this general structure:

```json
{
    "username": {
        "salt": "random_salt",
        "password_hash": "sha256_hash",
        "failed_attempts": 0,
        "locked": false
    }
}
```

The plaintext password is not stored.

---

## 🖥️ Application Screens

The application contains four main GUI screens:

### 1. Login Screen

Allows users to:

- Enter username
- Enter password
- Show/hide password
- Login
- Navigate to registration
- Navigate to demo unlock

### 2. Registration Screen

Allows new users to:

- Create a username
- Enter a password
- Confirm their password
- Register securely

### 3. Dashboard

Displayed after successful authentication.

It shows:

```text
AUTHENTICATION SUCCESSFUL

Welcome, username!

Account Status: SECURE
```

### 4. Demo Unlock Screen

Allows a locked account to be unlocked for demonstration purposes.

> **Important:** This functionality is included only for classroom/project demonstration. A production system should require administrator authentication or a secure account-recovery mechanism before unlocking an account.

---

## ⚙️ How to Run the Project

### Requirements

- Python 3.x
- Tkinter

Tkinter is included with most standard Python installations.

### Step 1 — Clone the Repository

```bash
git clone <your-repository-url>
```

### Step 2 — Open the Project

```bash
cd Password-Authentication-System
```

### Step 3 — Run the Application

```bash
python main.py
```

On some systems:

```bash
python3 main.py
```

The authentication GUI should open automatically.

---

## 🔄 Registration Flow

```text
User enters username/password
             ↓
Check whether username exists
             ↓
Generate random 16-byte salt
             ↓
       Salt + Password
             ↓
        UTF-8 Encoding
             ↓
           SHA-256
             ↓
       Password Hash
             ↓
Store Salt + Hash + Account Status
             ↓
     Registration Successful
```

---

## 🔄 Login Flow

```text
Enter Username + Password
             ↓
       Load User Data
             ↓
      Does User Exist?
             ↓
      Check Lock Status
             ↓
      Retrieve Stored Salt
             ↓
Salt + Entered Password
             ↓
           SHA-256
             ↓
      Calculated Hash
             ↓
Securely Compare with Stored Hash
          /          \
       Match        No Match
         ↓              ↓
     Successful    Failed Attempts + 1
         ↓              ↓
Reset Failed       3 Attempts?
Attempts             ↓
                   Lock Account
```

---

## 🛡️ Security Concepts Demonstrated

This project demonstrates several cybersecurity concepts:

### Authentication

Authentication verifies the identity of a user using their username and password.

### Password Hashing

Passwords are transformed into hashes rather than being stored directly.

### Salting

A unique random salt is combined with each password before hashing.

### Secure Hash Comparison

`hmac.compare_digest()` is used for security-sensitive comparison of calculated and stored hashes.

### Account Lockout

After three incorrect password attempts, the user's account is locked.

### Persistent Security State

Failed attempts and lock status are stored in the JSON database and survive application restarts.

---

## 🔐 Authentication vs Access Control

**Authentication** answers:

> Who are you?

The application verifies the user's identity using username and password.

**Access control** answers:

> What are you allowed to access?

In this prototype, successful authentication provides access to the authenticated dashboard, while locked or unauthenticated users are denied access.

---

## ⚠️ Security Limitations

This project is intended primarily as an **educational authentication prototype**.

Although salted SHA-256 demonstrates important hashing concepts, general-purpose SHA-256 is intentionally fast and is therefore **not the preferred method for password storage in a production system**.

A production application should consider:

- **Argon2id**
- **bcrypt**
- **scrypt**
- **PBKDF2**

Production systems should also use:

- A secured database instead of a plain JSON file
- Strong password policies
- Rate limiting
- Secure password recovery
- Protected administrator functionality
- Proper session management
- Multi-factor authentication where appropriate
- Secure logging and monitoring

---

## 🧪 Testing the Account Lockout

The lockout mechanism can be demonstrated using the following procedure:

1. Register a new user.
2. Attempt login with an incorrect password.
3. The system reports the remaining attempts.
4. Enter an incorrect password again.
5. Enter an incorrect password for the third time.
6. The account becomes locked.
7. Try entering the correct password.
8. Access remains denied because the account is locked.
9. Restart the application.
10. The account remains locked because the lock state is persistent.
11. Use **Demo Unlock** to unlock the account.
12. Login using the correct password.

---

## 📚 Key Functions

| Function | Purpose |
|---|---|
| `generate_salt()` | Generates a cryptographically secure random salt |
| `hash_password()` | Creates the salted SHA-256 password hash |
| `verify_password()` | Verifies entered password against stored hash |
| `register_user()` | Registers and stores a new user |
| `authenticate_user()` | Performs authentication and tracks failures |
| `unlock_account()` | Unlocks an account for demonstration |
| `load_users()` | Loads users from JSON |
| `save_users()` | Saves user information to JSON |
| `main()` | Starts the application |

---

## 👥 Team Contribution
