

# 🚀 **Password Manager – GUI + AES/PDF Export**

A secure personal password manager built in Python using **Tkinter**, **SQLite**, **Fernet encryption**, **AES-256 export**, and **Encrypted PDF export**.
Designed for simplicity, privacy, and offline use.

---

# 📌 **Features Overview**

## 🔐 1. **Master Password Login**

* The vault unlocks only when the correct master password is entered.
* Internally uses **Fernet encryption** to protect stored passwords.
* Wrong password = vault stays locked.

---

## 🗂 2. **Add New Password Entry**

Add a new record with:

* Website / App name
* Username / Email
* Password
* Built-in **password generator** to create strong passwords.

---

## 📋 3. **List All Saved Entries**

Displays all stored passwords in a scrollable table:

```
[id] website | username | password
```

---

## 🔍 4. **View a Single Entry**

View any entry by its ID:

* Shows full website, username, and password.
* **Copy Password** button to instantly copy to clipboard.

---

## ✏️ 5. **Update Entry**

Modify:

* Website
* Username
* Password
  Includes a password generator to create a new strong password.

---

## 🗑 6. **Delete Entry**

Remove a password entry permanently using its ID.

---

# 🔥 Export Features

Your app includes **two fully secure export formats**.

---

# 🧊 7. **Export as AES Encrypted JSON (.aesjson)**

Perfect for **Android decryption** using a small script.


---

# 📱 8. **Android Decrypt Support**

You can decrypt your `.aesjson` file on Android using: Pydroid 3.

This allows safe, offline viewing of passwords on your phone.

---

# 📄 9. **Export Encrypted PDF**

The easiest and most mobile-friendly backup option.

### 🔐 PDF Encryption:

* AES-256 via PikePDF
* Single password to unlock PDF
* Works on **any phone / tablet / PC**
* No Python required on phone

### PDF includes:

```
website | username | password
```

Auto-formatted across pages.

This is the best option for:
✔ Quick backup
✔ Reading passwords on phone
✔ Printing (if ever needed)

---

# 💾 10. **Local Encrypted SQLite Database**

* Stored completely offline
* Encrypted passwords
* No cloud syncing
* No internet usage
* Works permanently on your PC


---


# 🛡 Security Notes

✔ Master password is never stored.
✔ All passwords are encrypted using Fernet.
✔ AES export uses strong AES-256 encryption.
✔ PDF export is also AES-256 protected.
✔ No data is uploaded anywhere (100% offline).

---

