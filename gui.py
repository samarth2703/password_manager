import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from core import crypto, db as db_mod, generator
from utils import helpers
import json

# ---------------- LOGIN WINDOW ---------------- #

class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Password Manager – Login")
        self.root.geometry("350x200")

        tk.Label(self.root, text="Enter Master Password", font=("Arial", 12)).pack(pady=20)

        self.password_entry = tk.Entry(self.root, show="*", width=30)
        self.password_entry.pack()

        tk.Button(self.root, text="Unlock", command=self.unlock).pack(pady=15)

        self.root.mainloop()

    def unlock(self):
        master_pw = self.password_entry.get()

        try:
            cipher = crypto.get_cipher(master_pw)
            db_mod.init_db()
        except:
            messagebox.showerror("Error", "Invalid master password.")
            return

        self.root.destroy()
        MenuWindow(cipher)


# ---------------- MENU WINDOW ---------------- #

class MenuWindow:
    def __init__(self, cipher):
        self.cipher = cipher

        self.win = tk.Tk()
        self.win.title("Password Manager - GUI Menu")
        self.win.geometry("400x520")

        tk.Label(self.win, text="=== Password Manager Menu ===", font=("Arial", 14)).pack(pady=15)

        tk.Button(self.win, text="Add Entry", width=22, command=self.add_entry).pack(pady=5)
        tk.Button(self.win, text="List Entries", width=22, command=self.list_entries).pack(pady=5)
        tk.Button(self.win, text="View Entry", width=22, command=self.view_entry).pack(pady=5)
        tk.Button(self.win, text="Update Entry", width=22, command=self.update_entry).pack(pady=5)
        tk.Button(self.win, text="Delete Entry", width=22, command=self.delete_entry).pack(pady=5)

        # ---- AES EXPORT BUTTON ----
        tk.Button(self.win, text="Export AES JSON", width=22, command=self.export_aesjson).pack(pady=5)

        # ---- NEW PDF EXPORT BUTTON ----
        tk.Button(self.win, text="Export Encrypted PDF", width=22, command=self.export_pdf).pack(pady=5)

        tk.Button(self.win, text="Exit", width=22, command=self.win.destroy).pack(pady=20)

        self.win.mainloop()

    # ---- MENU FUNCTIONS ---- #

    def add_entry(self):
        AddWindow(self.cipher)

    def list_entries(self):
        ListWindow(self.cipher)

    def view_entry(self):
        eid = simpledialog.askinteger("View Entry", "Enter Entry ID:")
        if eid:
            ViewWindow(self.cipher, eid)

    def update_entry(self):
        eid = simpledialog.askinteger("Update Entry", "Enter Entry ID:")
        if eid:
            UpdateWindow(self.cipher, eid)

    def delete_entry(self):
        eid = simpledialog.askinteger("Delete Entry", "Enter Entry ID:")
        if eid:
            db_mod.delete_entry(eid)
            messagebox.showinfo("Deleted", f"Entry {eid} deleted successfully!")

    # -------- AES EXPORT FUNCTION -------- #

    def export_aesjson(self):
        from Crypto.Cipher import AES
        from Crypto.Protocol.KDF import PBKDF2
        from Crypto.Random import get_random_bytes
        import base64

        entries = db_mod.list_entries(self.cipher)
        if not entries:
            messagebox.showinfo("Export", "No entries to export.")
            return

        payload = [{"website": e["website"], "username": e["username"], "password": e["password"]} for e in entries]
        json_bytes = json.dumps(payload).encode()

        pw = simpledialog.askstring("Export Password", "Enter password to encrypt AES file:", show="*")
        if not pw:
            messagebox.showerror("Error", "Password required!")
            return

        salt = get_random_bytes(16)
        key = PBKDF2(pw, salt, dkLen=32, count=200000)
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)

        pad_len = 16 - (len(json_bytes) % 16)
        json_bytes += bytes([pad_len]) * pad_len

        encrypted = cipher.encrypt(json_bytes)

        export_data = {
            "salt": base64.b64encode(salt).decode(),
            "iv": base64.b64encode(iv).decode(),
            "data": base64.b64encode(encrypted).decode()
        }

        path = filedialog.asksaveasfilename(title="Save AES Encrypted Export",
                                            defaultextension=".aesjson",
                                            filetypes=[("AES JSON", "*.aesjson")])
        if not path:
            return

        with open(path, "w") as f:
            json.dump(export_data, f)

        messagebox.showinfo("Success", f"AES Encrypted JSON saved:\n{path}")

    # -------- PDF EXPORT FUNCTION (NEW) -------- #

    def export_pdf(self):
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        import pikepdf
        import os

        entries = db_mod.list_entries(self.cipher)
        if not entries:
            messagebox.showinfo("Export", "No entries to export.")
            return

        pw = simpledialog.askstring("PDF Password", "Enter password to protect PDF:", show="*")
        if not pw:
            messagebox.showerror("Error", "Password required!")
            return

        path = filedialog.asksaveasfilename(title="Save Encrypted PDF",
                                            defaultextension=".pdf",
                                            filetypes=[("PDF Files", "*.pdf")])
        if not path:
            return

        temp_pdf = path.replace(".pdf", "_temp.pdf")

        try:
            c = canvas.Canvas(temp_pdf, pagesize=letter)
            c.setFont("Helvetica", 11)

            y = 750
            c.drawString(50, 780, "Password Vault Export")
            c.drawString(50, 765, "---------------------------------------")

            for e in entries:
                line = f"{e['website']} | {e['username']} | {e['password']}"
                c.drawString(50, y, line)
                y -= 20

                if y < 50:
                    c.showPage()
                    c.setFont("Helvetica", 11)
                    y = 750

            c.save()

            pdf = pikepdf.open(temp_pdf)
            pdf.save(path, encryption=pikepdf.Encryption(owner=pw, user=pw, R=6))
            pdf.close()

            os.remove(temp_pdf)

            messagebox.showinfo("Success", f"Encrypted PDF saved:\n{path}")

        except Exception as e:
            messagebox.showerror("PDF Export Error", f"Failed:\n{e}")

# ---------------- ADD ENTRY WINDOW ---------------- #

class AddWindow:
    def __init__(self, cipher):
        self.cipher = cipher

        self.win = tk.Toplevel()
        self.win.title("Add Entry")
        self.win.geometry("350x350")

        tk.Label(self.win, text="Website:").pack()
        self.website = tk.Entry(self.win)
        self.website.pack()

        tk.Label(self.win, text="Username:").pack()
        self.username = tk.Entry(self.win)
        self.username.pack()

        tk.Label(self.win, text="Password:").pack()
        self.password = tk.Entry(self.win)
        self.password.pack()

        tk.Button(self.win, text="Generate Password", command=self.generate_password).pack(pady=10)
        tk.Button(self.win, text="Save", command=self.save_entry).pack(pady=10)

    def generate_password(self):
        pw = generator.generate_password()
        self.password.delete(0, tk.END)
        self.password.insert(0, pw)

    def save_entry(self):
        w = self.website.get()
        u = self.username.get()
        p = self.password.get()

        if not w or not u or not p:
            messagebox.showerror("Error", "All fields are required!")
            return

        db_mod.add_entry(self.cipher, w, u, p)
        messagebox.showinfo("Saved", "Entry saved successfully!")
        self.win.destroy()


# ---------------- LIST WINDOW ---------------- #

class ListWindow:
    def __init__(self, cipher):
        self.cipher = cipher

        self.win = tk.Toplevel()
        self.win.title("List Entries")
        self.win.geometry("600x400")

        self.table = ttk.Treeview(self.win, columns=("Entry"), show="headings")
        self.table.heading("Entry", text="Saved Entries")
        self.table.pack(fill=tk.BOTH, expand=True)

        entries = db_mod.list_entries(self.cipher)
        for e in entries:
            formatted = f"[{e['id']}] {e['website']} | {e['username']} | {e['password']}"
            self.table.insert("", tk.END, values=(formatted,))


# ---------------- VIEW ENTRY WINDOW ---------------- #

class ViewWindow:
    def __init__(self, cipher, entry_id):
        self.cipher = cipher
        entry = db_mod.get_entry_by_id(cipher, entry_id)

        self.win = tk.Toplevel()
        self.win.title("View Entry")
        self.win.geometry("500x200")

        if not entry:
            tk.Label(self.win, text="Entry not found!").pack()
            return

        formatted = f"[{entry['id']}] {entry['website']} | {entry['username']} | {entry['password']}"
        tk.Label(self.win, text=formatted, font=("Arial", 12)).pack(pady=20)

        tk.Button(self.win, text="Copy Password",
                  command=lambda: helpers.copy_to_clipboard(entry['password'])).pack()


# ---------------- UPDATE ENTRY WINDOW ---------------- #

class UpdateWindow:
    def __init__(self, cipher, eid):
        self.cipher = cipher
        self.eid = eid
        self.entry = db_mod.get_entry_by_id(cipher, eid)

        self.win = tk.Toplevel()
        self.win.title("Update Entry")
        self.win.geometry("400x400")

        if not self.entry:
            tk.Label(self.win, text="Entry not found!").pack()
            return

        tk.Label(self.win, text="Website:").pack()
        self.website = tk.Entry(self.win)
        self.website.insert(0, self.entry["website"])
        self.website.pack()

        tk.Label(self.win, text="Username:").pack()
        self.username = tk.Entry(self.win)
        self.username.insert(0, self.entry["username"])
        self.username.pack()

        tk.Label(self.win, text="Password:").pack()
        self.password = tk.Entry(self.win)
        self.password.insert(0, self.entry["password"])
        self.password.pack()

        tk.Button(self.win, text="Generate Password", command=self.generate_password).pack(pady=10)
        tk.Button(self.win, text="Save Changes", command=self.apply_update).pack(pady=10)

    def generate_password(self):
        pw = generator.generate_password()
        self.password.delete(0, tk.END)
        self.password.insert(0, pw)

    def apply_update(self):
        db_mod.update_entry(
            self.cipher,
            self.eid,
            self.website.get(),
            self.username.get(),
            self.password.get()
        )
        messagebox.showinfo("Updated", "Entry updated successfully!")
        self.win.destroy()


# ---------------- START GUI ---------------- #

def run_gui():
    LoginWindow()


if __name__ == "__main__":
    run_gui()
