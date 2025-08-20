import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os, sys, json, requests

# ✅ Hidden Root Initialization
root = tk.Tk()
root.withdraw()  # Keep master root hidden but alive

# ✅ Resource Path Helper
def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

# ---------- MANUAL ENTRY ----------
def open_manualentry_window():
    win = tk.Toplevel(root)
    win.title("Manual TC Entry")
    win.state('zoomed')
    win.configure(bg="white")

    API_URL = "http://localhost/tc/save.php"  # Update if needed

    def submit_form(entries):
        data = {key: entry.get() for key, entry in entries.items()}
        try:
            response = requests.post(API_URL, json=data)
            res = response.json()
            if res.get("status") == "success":
                messagebox.showinfo("Success", res.get("message"))
            else:
                messagebox.showerror("Error", res.get("message"))
        except Exception as e:
            messagebox.showerror("Error", f"Could not send data: {e}")

    title = tk.Label(win, text="Manual TC Entry Form",
                     font=("Helvetica", 20, "bold"),
                     bg="white", fg="#004080")
    title.pack(pady=20)

    fields = {
        "serials": "Serials", "rollnum": "Roll No",
        "college_name": "College Name", "district": "District",
        "student_name": "Student Name", "parent_name": "Parent Name",
        "nationality": "Nationality", "religion": "Religion", "caste": "Caste",
        "gender": "Gender", "dob": "Date of Birth", "admission_date": "Admission Date",
        "batch": "Batch", "partI": "Part I", "partIII": "Part III",
        "medium": "Medium", "fees_due": "Fee Due", "medical": "Medical Report",
        "date_left": "Left Date", "conduct": "Conduct",
        "applied_date": "TC Applied Date", "issue_date": "TC Issued Date",
        "qualified": "Qualified Status", "programme_study": "Programme of Study",
        "duration": "Duration", "umis_no": "UMIS No"
    }

    entries = {}
    form_frame = tk.Frame(win, bg="white")
    form_frame.pack(pady=10, padx=20)

    for idx, (field_key, label_text) in enumerate(fields.items()):
        row = tk.Frame(form_frame, bg="white")
        row.grid(row=idx // 3, column=idx % 3, padx=20, pady=10, sticky="w")
        tk.Label(row, text=label_text + ":", font=("Segoe UI", 12), bg="white").pack(anchor="w")
        entry = tk.Entry(row, width=30, font=("Segoe UI", 12))
        entry.pack()
        entries[field_key] = entry

    tk.Button(win, text="Submit",
              command=lambda: submit_form(entries),
              font=("Segoe UI", 14, "bold"),
              bg="#28a745", fg="white",
              activebackground="#1e7e34",
              width=20, height=2,
              relief="flat", cursor="hand2").pack(pady=30)

# ---------- PRINT ----------
def open_print_window():
    win = tk.Toplevel(root)
    win.title("Print TC")
    win.state('zoomed')
    win.configure(bg="white")

    try:
        with open(resource_path("selected_data.json"), "r") as f:
            data = json.load(f)
    except Exception as e:
        messagebox.showerror("Error", f"Could not load selected data:\n{e}")
        return

    tk.Label(win, text="Transfer Certificate - Print Preview",
             font=("Helvetica", 18, "bold"), bg="white", fg="#333").pack(pady=20)

    info_frame = tk.Frame(win, bg="white")
    info_frame.pack(pady=10)

    meta_text = f"Shift: {data['shift']}   Batch: {data['batch']}   Class: {data['class']}   Dept: {data['deptcode']}"
    tk.Label(info_frame, text=meta_text, font=("Segoe UI", 12), bg="white", fg="#444").pack(pady=5)

    students_frame = tk.Frame(win, bg="white")
    tk.Label(students_frame, text="Selected Students:", font=("Segoe UI", 14, "bold"),
             bg="white", fg="#222").pack(anchor="w", padx=20, pady=5)

    listbox = tk.Listbox(students_frame, font=("Courier New", 12), width=50, height=20)
    listbox.pack(padx=20, pady=10, fill="both", expand=True)

    for regno in data.get("selected_regnos", []):
        listbox.insert(tk.END, regno)

    def do_print():
        messagebox.showinfo("Print", "Printing certificates...\n(This is where actual print/PDF logic goes.)")

    tk.Button(win, text="Print", command=do_print,
              font=("Segoe UI", 14, "bold"), bg="#3498db", fg="white",
              activebackground="#2e86de", relief="flat",
              width=15, height=1).pack(pady=20)

# ---------- NEW TC ----------
def open_newtc_window():
    win = tk.Toplevel(root)
    win.title("TC Form - Student Selection")
    win.state('zoomed')
    win.configure(bg="#f8f8ff")

    departments_list = []
    selected_vars = []
    API_BASE = "https://service.sjctni.edu/TC"
    SHIFT = os.environ.get("SHIFT", "1")

    def deselect_all():
        for var, _ in selected_vars: var.set(False)

    def select_all():
        for var, _ in selected_vars: var.set(True)

    def load_departments():
        try:
            url = f"{API_BASE}/getdepartments_{SHIFT}.php"
            response = requests.get(url)
            departments = response.json()
            departments.sort(key=lambda d: d['deptcode'])
            departments_list.clear()
            departments_list.extend(departments)
            dept_combobox['values'] = [f"{d['deptcode']} - {d['deptname']}" for d in departments]
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load departments:\n{e}")

    def fetch_students():
        nonlocal selected_vars
        batch, cls, dept = batch_combobox.get(), class_combobox.get(), dept_combobox.get()
        if not all([batch, cls, dept]):
            messagebox.showwarning("Missing Fields", "Please fill all filters."); return
        batch_code, class_code, deptcode = batch[-2:], cls[0].lower(), dept.split(" - ")[0]
        try:
            url = f"{API_BASE}/regno.php"
            params = {"batch": batch_code, "class": class_code, "deptcode": deptcode, "shift": SHIFT}
            regnos = requests.get(url, params=params).json()
            regnos.sort()
            for w in scrollable_frame.winfo_children(): w.destroy()
            selected_vars = []
            if not regnos: tk.Label(scrollable_frame, text="No students found").pack(); return
            max_rows, col, row = 22, 0, 0
            for reg in regnos:
                var = tk.BooleanVar()
                cb = tk.Checkbutton(scrollable_frame, text=reg, variable=var,
                                    font=("Courier New", 12), anchor="w", padx=10)
                cb.grid(row=row, column=col, sticky="w")
                selected_vars.append((var, reg))
                row += 1
                if row >= max_rows: row, col = 0, col+1
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch:\n{e}")

    def go_to_next():
        selected_regnos = [reg for var, reg in selected_vars if var.get()]
        if not selected_regnos:
            messagebox.showwarning("No Selection", "Please select at least one student."); return
        data = {"shift": SHIFT,
                "batch": batch_combobox.get()[-2:],
                "class": class_combobox.get()[0].lower(),
                "deptcode": dept_combobox.get().split(" - ")[0],
                "selected_regnos": selected_regnos}
        with open("selected_data.json", "w") as f: json.dump(data, f)
        open_print_window()

    filters_frame = ttk.LabelFrame(win, text="Filter Students", padding=20)
    filters_frame.pack(fill="x", padx=20, pady=10)
    ttk.Label(filters_frame, text="Batch:").grid(row=0, column=0, padx=10, pady=5)
    batch_combobox = ttk.Combobox(filters_frame, values=["2022","2023","2024","2025","2026","2027"], width=10)
    batch_combobox.grid(row=0, column=1)
    ttk.Label(filters_frame, text="UG/PG:").grid(row=0, column=2, padx=10, pady=5)
    class_combobox = ttk.Combobox(filters_frame, values=["UG","PG"], width=10)
    class_combobox.grid(row=0, column=3)
    ttk.Label(filters_frame, text="Department:").grid(row=0, column=4, padx=10, pady=5)
    dept_combobox = ttk.Combobox(filters_frame, width=38)
    dept_combobox.grid(row=0, column=5)

    main_frame = ttk.Frame(win, padding=20)
    main_frame.pack(fill="both", expand=True)
    listbox_frame = ttk.LabelFrame(main_frame, text="Students", padding=60)
    listbox_frame.grid(row=0, column=0, sticky="nsew")
    canvas = tk.Canvas(listbox_frame, width=1100, height=800)
    scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    scrollable_frame = ttk.Frame(canvas)
    canvas.create_window((0,0), window=scrollable_frame, anchor="nw")
    scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    button_frame = ttk.Frame(main_frame); button_frame.grid(row=0, column=1, sticky="n", padx=20)
    ttk.Button(button_frame, text="Get Reg. No.", command=fetch_students).pack(pady=10, fill="x")
    ttk.Button(button_frame, text="Select All", command=select_all).pack(pady=10, fill="x")
    ttk.Button(button_frame, text="Deselect All", command=deselect_all).pack(pady=10, fill="x")
    ttk.Button(button_frame, text="Next →", command=go_to_next).pack(pady=30, fill="x")

    win.after(100, load_departments)

# ---------- DASHBOARD ----------
def open_dashboard_window(shift):
    os.environ["SHIFT"] = shift
    dash = tk.Toplevel(root)
    dash.title(f"Menu - Shift {shift}")
    dash.state('zoomed')
    dash.configure(bg="#f5faff")

    header_font, button_font = ("Segoe UI", 26, "bold"), ("Segoe UI", 14, "bold")
    tk.Label(dash, text=f"Transfer Certificate (TC) Menu - Shift {shift}",
             font=header_font, bg="#f5faff", fg="#2c3e50").pack(pady=50)

    def create_button(text, command):
        btn = tk.Button(dash, text=text, command=command,
                        font=button_font, bg="#007acc", fg="white",
                        activebackground="#005999", relief="flat",
                        height=2, width=25, cursor="hand2")
        btn.pack(pady=20)
        btn.bind("<Enter>", lambda e: btn.config(bg="#005999"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#007acc"))

    create_button("Manual TC Entry", open_manualentry_window)
    create_button("Generate TC", open_newtc_window)

    def do_logout():
        dash.destroy()
        open_login_window()

    tk.Button(dash, text="Logout", command=do_logout,
              font=("Segoe UI", 12, "bold"),
              bg="#e74c3c", fg="white",
              activebackground="#c0392b",
              relief="flat", width=10).pack(side="top", pady=20)

    tk.Label(dash, text="© Created by JCICT-ERP Team",
             font=("Segoe UI", 10), bg="#f5faff", fg="gray").pack(side="bottom", pady=20)

# ---------- LOGIN ----------
def open_login_window():
    login_win = tk.Toplevel(root)
    login_win.title("Login Page")
    login_win.state('zoomed')
    login_win.configure(bg="white")

    style = ttk.Style()
    style.configure("TEntry", padding=10, relief="flat", font=("Segoe UI", 14))
    style.configure("TButton", padding=10, font=("Segoe UI", 14, "bold"),
                    background="#3498db", foreground="white")
    style.map("TButton",
              background=[("active", "#2e86de")],
              foreground=[("active", "white")])

    logo_path = resource_path(os.path.join("assets", "sjclogo.png"))
    try:
        logo_img = Image.open(logo_path).resize((140, 250))
        logo = ImageTk.PhotoImage(logo_img)
        logo_label = tk.Label(login_win, image=logo, bg="white")
        logo_label.image = logo
        logo_label.pack(pady=20)
    except Exception:
        tk.Label(login_win, text="Logo Missing", bg="white", fg="red").pack(pady=20)

    form_frame = tk.Frame(login_win, bg="white")
    form_frame.pack(pady=10)

    shift_label = tk.Label(form_frame, text="TC ENTRY PORTAL (SHIFT 1)",
                           font=("Segoe UI", 16, "bold"), bg="white", fg="#5334CB")
    shift_label.pack(pady=5)

    user_entry = ttk.Entry(form_frame, width=30, font=("Segoe UI", 14))
    user_entry.insert(0, "User ID")
    user_entry.pack(pady=10, ipady=8)

    pass_entry = ttk.Entry(form_frame, width=30, font=("Segoe UI", 14))
    pass_entry.insert(0, "Password")
    pass_entry.pack(pady=15, ipady=8)

    def clear_entry(event, entry, default_text, is_password=False):
        if entry.get() == default_text:
            entry.delete(0, tk.END)
            if is_password:
                entry.config(show="*")
            else:
                entry.config(show="")

    def restore_entry(event, entry, default_text):
        if entry.get() == "":
            entry.insert(0, default_text)
            entry.config(show="")

    user_entry.bind("<FocusIn>", lambda e: clear_entry(e, user_entry, "User ID"))
    user_entry.bind("<FocusOut>", lambda e: restore_entry(e, user_entry, "User ID"))
    pass_entry.bind("<FocusIn>", lambda e: clear_entry(e, pass_entry, "Password", is_password=True))
    pass_entry.bind("<FocusOut>", lambda e: restore_entry(e, pass_entry, "Password"))

    def login(event=None):
        user, pwd = user_entry.get(), pass_entry.get()
        if user.startswith("ad") and pwd == "1":
            shift = user[-1]
            login_win.destroy()
            open_dashboard_window(shift)
        else:
            messagebox.showerror("Login Failed", "Invalid credentials!")

    def on_enter(e): login_btn.config(bg="#2e86de")
    def on_leave(e): login_btn.config(bg="#3498db")

    login_btn = tk.Button(form_frame, text="Login", command=login,
                          font=("Segoe UI", 14, "bold"),
                          bg="#3498db", fg="white",
                          activebackground="#2e86de",
                          relief="flat", width=15, height=1)
    login_btn.bind("<Enter>", on_enter)
    login_btn.bind("<Leave>", on_leave)
    login_btn.pack(pady=15)

    footer = tk.Label(login_win, text="© Created by JCICT-ERP Team",
                      font=("Segoe UI", 10), bg="white", fg="gray")
    footer.pack(side="bottom", pady=10)

    user_entry.bind("<Return>", lambda event: pass_entry.focus())
    pass_entry.bind("<Return>", login)

# ---------- RUN ----------
if __name__ == "__main__":
    open_login_window()
    root.mainloop()
