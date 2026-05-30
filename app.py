import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import re

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
""")

conn.commit()

# ---------------- VALIDATION ---------------- #

def validate_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)

def validate_date(dob):
    try:
        dob_date = datetime.strptime(dob, "%Y-%m-%d")
        return dob_date <= datetime.now()
    except:
        return False

# ---------------- AI PREDICTION ---------------- #

def predict_health(glucose, haemoglobin, cholesterol):

    remarks = []

    glucose = float(glucose)
    haemoglobin = float(haemoglobin)
    cholesterol = float(cholesterol)

    if glucose > 140:
        remarks.append("High Diabetes Risk")

    if haemoglobin < 12:
        remarks.append("Possible Anemia")

    if cholesterol > 200:
        remarks.append("High Cholesterol Risk")

    if len(remarks) == 0:
        return "Healthy"

    return ", ".join(remarks)

# ---------------- CRUD FUNCTIONS ---------------- #

def add_record():

    name = name_entry.get()
    dob = dob_entry.get()
    email = email_entry.get()
    glucose = glucose_entry.get()
    haemoglobin = haemoglobin_entry.get()
    cholesterol = cholesterol_entry.get()

    # Validation
    if not name or not dob or not email:
        messagebox.showerror("Error", "All fields are required")
        return

    if not validate_email(email):
        messagebox.showerror("Error", "Invalid Email")
        return

    if not validate_date(dob):
        messagebox.showerror("Error", "Invalid Date")
        return

    try:
        float(glucose)
        float(haemoglobin)
        float(cholesterol)
    except:
        messagebox.showerror("Error", "Blood values must be numeric")
        return

    remarks = predict_health(glucose, haemoglobin, cholesterol)

    cursor.execute("""
    INSERT INTO patients 
    (full_name, dob, email, glucose, haemoglobin, cholesterol, remarks)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (name, dob, email, glucose, haemoglobin, cholesterol, remarks))

    conn.commit()

    messagebox.showinfo("Success", "Record Added")

    clear_fields()
    show_records()

def show_records():

    for row in tree.get_children():
        tree.delete(row)

    cursor.execute("SELECT * FROM patients")
    rows = cursor.fetchall()

    for row in rows:
        tree.insert("", tk.END, values=row)

def delete_record():

    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a record")
        return

    item = tree.item(selected)
    record_id = item['values'][0]

    cursor.execute("DELETE FROM patients WHERE id=?", (record_id,))
    conn.commit()

    messagebox.showinfo("Deleted", "Record Deleted")

    show_records()

def update_record():

    selected = tree.selection()

    if not selected:
        messagebox.showerror("Error", "Select a record")
        return

    item = tree.item(selected)
    record_id = item['values'][0]

    name = name_entry.get()
    dob = dob_entry.get()
    email = email_entry.get()
    glucose = glucose_entry.get()
    haemoglobin = haemoglobin_entry.get()
    cholesterol = cholesterol_entry.get()

    remarks = predict_health(glucose, haemoglobin, cholesterol)

    cursor.execute("""
    UPDATE patients
    SET full_name=?, dob=?, email=?, glucose=?, haemoglobin=?, cholesterol=?, remarks=?
    WHERE id=?
    """, (name, dob, email, glucose, haemoglobin, cholesterol, remarks, record_id))

    conn.commit()

    messagebox.showinfo("Updated", "Record Updated")

    clear_fields()
    show_records()

def select_record(event):

    selected = tree.selection()

    if selected:

        item = tree.item(selected)
        values = item['values']

        clear_fields()

        name_entry.insert(0, values[1])
        dob_entry.insert(0, values[2])
        email_entry.insert(0, values[3])
        glucose_entry.insert(0, values[4])
        haemoglobin_entry.insert(0, values[5])
        cholesterol_entry.insert(0, values[6])

def clear_fields():

    name_entry.delete(0, tk.END)
    dob_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    glucose_entry.delete(0, tk.END)
    haemoglobin_entry.delete(0, tk.END)
    cholesterol_entry.delete(0, tk.END)

# ---------------- GUI ---------------- #

root = tk.Tk()
root.title("Health Prediction Application")
root.geometry("1100x600")
root.configure(bg="white")

title = tk.Label(root, text="Health Prediction System",
                 font=("Arial", 20, "bold"),
                 bg="white",
                 fg="darkblue")

title.pack(pady=10)

# Form Frame
form_frame = tk.Frame(root, bg="white")
form_frame.pack(pady=10)

# Labels & Entries
labels = [
    "Full Name",
    "Date of Birth (YYYY-MM-DD)",
    "Email",
    "Glucose",
    "Haemoglobin",
    "Cholesterol"
]

for i, label in enumerate(labels):

    tk.Label(form_frame,
             text=label,
             bg="white",
             font=("Arial", 11)).grid(row=i, column=0, padx=10, pady=5)

entries = []

name_entry = tk.Entry(form_frame, width=30)
dob_entry = tk.Entry(form_frame, width=30)
email_entry = tk.Entry(form_frame, width=30)
glucose_entry = tk.Entry(form_frame, width=30)
haemoglobin_entry = tk.Entry(form_frame, width=30)
cholesterol_entry = tk.Entry(form_frame, width=30)

entry_list = [
    name_entry,
    dob_entry,
    email_entry,
    glucose_entry,
    haemoglobin_entry,
    cholesterol_entry
]

for i, entry in enumerate(entry_list):
    entry.grid(row=i, column=1, padx=10, pady=5)

# Buttons
button_frame = tk.Frame(root, bg="white")
button_frame.pack(pady=10)

tk.Button(button_frame,
          text="Add Record",
          command=add_record,
          bg="green",
          fg="white",
          width=15).grid(row=0, column=0, padx=10)

tk.Button(button_frame,
          text="Update Record",
          command=update_record,
          bg="orange",
          fg="white",
          width=15).grid(row=0, column=1, padx=10)

tk.Button(button_frame,
          text="Delete Record",
          command=delete_record,
          bg="red",
          fg="white",
          width=15).grid(row=0, column=2, padx=10)

tk.Button(button_frame,
          text="Clear",
          command=clear_fields,
          bg="gray",
          fg="white",
          width=15).grid(row=0, column=3, padx=10)

# Table
columns = (
    "ID",
    "Name",
    "DOB",
    "Email",
    "Glucose",
    "Haemoglobin",
    "Cholesterol",
    "Remarks"
)

tree = ttk.Treeview(root, columns=columns, show="headings", height=12)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130)

tree.pack(pady=20)

tree.bind("<ButtonRelease-1>", select_record)

show_records()

root.mainloop()