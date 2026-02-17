import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime

class BazaDeDate:
    """Gestionează conexiunea și operațiunile SQL pentru facultate."""
    def __init__(self, db_name="catalog_universitar.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.creare_tabele()

    def creare_tabele(self):
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS studenti (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                nume TEXT NOT NULL,
                                an INTEGER NOT NULL)''')
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS note (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                student_id INTEGER,
                                materie TEXT NOT NULL,
                                nota REAL NOT NULL,
                                data TEXT NOT NULL,
                                FOREIGN KEY (student_id) REFERENCES studenti (id))''')
        self.conn.commit()

    def adauga_student(self, nume, an):
        self.cursor.execute("INSERT INTO studenti (nume, an) VALUES (?, ?)", (nume, an))
        self.conn.commit()

    def get_studenti(self):
        self.cursor.execute("SELECT * FROM studenti")
        return self.cursor.fetchall()

    def sterge_student(self, student_id):
        # Mai întâi ștergem toate notele asociate acelui student
        self.cursor.execute("DELETE FROM note WHERE student_id = ?", (student_id,))
        # Apoi ștergem studentul
        self.cursor.execute("DELETE FROM studenti WHERE id = ?", (student_id,))
        self.conn.commit()

    def adauga_nota(self, student_id, materie, nota):
        data = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.cursor.execute("INSERT INTO note (student_id, materie, nota, data) VALUES (?, ?, ?, ?)", 
                            (student_id, materie, nota, data))
        self.conn.commit()

    def get_note(self, student_id):
        self.cursor.execute("SELECT id, materie, nota, data FROM note WHERE student_id = ?", (student_id,))
        return self.cursor.fetchall()

    def modifica_nota(self, nota_id, noua_nota):
        self.cursor.execute("UPDATE note SET nota = ? WHERE id = ?", (noua_nota, nota_id))
        self.conn.commit()

class CatalogApp:
    """Interfața Grafică (GUI) Modernizată."""
    def __init__(self, root):
        self.db = BazaDeDate()
        self.root = root
        self.root.title("🎓 Catalog Electronic Universitar")
        self.root.geometry("950x550")
        self.root.configure(bg="#F4F6F9")
        
        self.student_selectat_id = None
        self.setari_stil()
        self.construieste_interfata()
        self.incarca_studenti()

    def setari_stil(self):
        stil = ttk.Style()
        stil.theme_use("clam")
        
        stil.configure("Treeview", background="#FFFFFF", foreground="#333333", rowheight=30,
                       fieldbackground="#FFFFFF", font=("Segoe UI", 10))
        stil.map('Treeview', background=[('selected', '#4A90E2')])
        
        stil.configure("Treeview.Heading", background="#E1E5EB", foreground="#2C3E50", 
                       font=("Segoe UI", 11, "bold"), borderwidth=0)
        
        stil.configure("TFrame", background="#F4F6F9")
        stil.configure("TLabelFrame", background="#F4F6F9", font=("Segoe UI", 11, "bold"), foreground="#2C3E50")
        stil.configure("TLabel", background="#F4F6F9", font=("Segoe UI", 10))

    def construieste_interfata(self):
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # --- Frame Stânga - Studenți ---
        frame_stanga = ttk.LabelFrame(main_frame, text=" 👥 Lista Studenți ")
        frame_stanga.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        coloane_studenti = ("ID", "Nume", "An Studiu")
        self.tree_studenti = ttk.Treeview(frame_stanga, columns=coloane_studenti, show="headings", selectmode="browse")
        for col in coloane_studenti:
            self.tree_studenti.heading(col, text=col)
            self.tree_studenti.column(col, width=80 if col != "Nume" else 180, anchor=tk.CENTER)
        self.tree_studenti.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tree_studenti.bind("<<TreeviewSelect>>", self.on_student_selectat)

        btn_adauga_student = tk.Button(frame_stanga, text="➕ Adaugă Student", bg="#2ECC71", fg="white", 
                                       font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", 
                                       command=self.popup_adauga_student)
        btn_adauga_student.pack(pady=(0, 5), padx=10, fill=tk.X, ipady=5)

        # Buton Nou: Șterge Student
        btn_sterge_student = tk.Button(frame_stanga, text="🗑️ Șterge Student", bg="#E74C3C", fg="white", 
                                       font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", 
                                       command=self.sterge_student_selectat)
        btn_sterge_student.pack(pady=(0, 10), padx=10, fill=tk.X, ipady=5)

        # --- Frame Dreapta - Note & Materii ---
        frame_dreapta = ttk.LabelFrame(main_frame, text=" 📚 Materii și Note (Student Selectat) ")
        frame_dreapta.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        coloane_note = ("ID", "Materie", "Nota", "Data")
        self.tree_note = ttk.Treeview(frame_dreapta, columns=coloane_note, show="headings", selectmode="browse")
        for col in coloane_note:
            self.tree_note.heading(col, text=col)
            self.tree_note.column(col, width=60 if col in ("ID", "Nota") else 140, anchor=tk.CENTER)
        self.tree_note.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        frame_butoane_note = ttk.Frame(frame_dreapta)
        frame_butoane_note.pack(fill=tk.X, padx=10, pady=(0, 10))

        tk.Button(frame_butoane_note, text="➕ Adaugă Notă", bg="#3498DB", fg="white", 
                  font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", 
                  command=self.popup_adauga_nota).pack(side=tk.LEFT, padx=(0, 5), expand=True, fill=tk.X, ipady=5)
        
        tk.Button(frame_butoane_note, text="✏️ Modifică Notă", bg="#F39C12", fg="white", 
                  font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", 
                  command=self.popup_modifica_nota).pack(side=tk.LEFT, padx=(5, 0), expand=True, fill=tk.X, ipady=5)
        
        # --- Buton Export Jos ---
        tk.Button(self.root, text="📥 Exportă Situația în CSV", bg="#34495E", fg="white", 
                  font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", 
                  command=self.exporta_csv).pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=(0, 20), ipady=8)

    def incarca_studenti(self):
        for rand in self.tree_studenti.get_children():
            self.tree_studenti.delete(rand)
        for idx, student in enumerate(self.db.get_studenti()):
            tag = 'par' if idx % 2 == 0 else 'impar'
            self.tree_studenti.insert("", tk.END, values=student, tags=(tag,))
            
        self.tree_studenti.tag_configure('par', background='#FDFDFD')
        self.tree_studenti.tag_configure('impar', background='#F4F6F9')

    def on_student_selectat(self, event):
        selectie = self.tree_studenti.selection()
        if selectie:
            item = self.tree_studenti.item(selectie[0])
            self.student_selectat_id = item['values'][0]
            self.incarca_note()

    def incarca_note(self):
        for rand in self.tree_note.get_children():
            self.tree_note.delete(rand)
        if self.student_selectat_id:
            for idx, nota in enumerate(self.db.get_note(self.student_selectat_id)):
                tag = 'par' if idx % 2 == 0 else 'impar'
                self.tree_note.insert("", tk.END, values=nota, tags=(tag,))
            
            self.tree_note.tag_configure('par', background='#FDFDFD')
            self.tree_note.tag_configure('impar', background='#F4F6F9')

    # --- Funcție Nouă: Ștergere Student ---
    def sterge_student_selectat(self):
        selectie = self.tree_studenti.selection()
        if not selectie:
            messagebox.showwarning("Atenție", "Selectează un student din listă pentru a-l șterge!")
            return

        item = self.tree_studenti.item(selectie[0])
        student_id = item['values'][0]
        nume_student = item['values'][1]

        # Cerem confirmare înainte de ștergere
        raspuns = messagebox.askyesno("Confirmare Ștergere", 
                                      f"Ești sigur că vrei să ștergi studentul '{nume_student}'?\n\nToate notele sale vor fi șterse definitiv!")
        
        if raspuns: # Dacă utilizatorul apasă pe 'Yes'
            self.db.sterge_student(student_id)
            self.student_selectat_id = None
            self.incarca_studenti()
            self.incarca_note() # Va goli tabelul din dreapta
            messagebox.showinfo("Succes", f"Studentul '{nume_student}' a fost șters.")

    # --- Pop-ups ---
    def fereastra_popup(self, titlu, dimensiune="300x250"):
        top = tk.Toplevel(self.root)
        top.title(titlu)
        top.geometry(dimensiune)
        top.configure(bg="#F4F6F9")
        top.resizable(False, False)
        top.transient(self.root)
        top.grab_set()
        return top

    def popup_adauga_student(self):
        top = self.fereastra_popup("👤 Adaugă Student", "300x200")
        
        ttk.Label(top, text="Nume Complet:").pack(pady=(15, 5))
        entry_nume = ttk.Entry(top, width=30, font=("Segoe UI", 10))
        entry_nume.pack(pady=5)
        
        ttk.Label(top, text="An de studiu:").pack(pady=5)
        combo_an = ttk.Combobox(top, values=["1", "2", "3", "4", "Master 1", "Master 2"], state="readonly", width=28)
        combo_an.set("1")
        combo_an.pack(pady=5)

        def salveaza():
            nume = entry_nume.get().strip()
            an = combo_an.get()
            if nume and an:
                self.db.adauga_student(nume, an)
                self.incarca_studenti()
                top.destroy()
            else:
                messagebox.showwarning("Eroare", "Completează numele!", parent=top)

        tk.Button(top, text="Salvează", bg="#2ECC71", fg="white", relief="flat", font=("Segoe UI", 10, "bold"), 
                  command=salveaza).pack(pady=15, fill=tk.X, padx=40, ipady=3)

    def popup_adauga_nota(self):
        if not self.student_selectat_id:
            messagebox.showwarning("Atenție", "Selectează un student din tabelul din stânga!")
            return

        top = self.fereastra_popup("📘 Adaugă Notă", "300x250")

        ttk.Label(top, text="Materie:").pack(pady=(15, 5))
        materii = ["Programare Orientată pe Obiecte", "Analiză Matematică", "Baze de Date", 
                   "Sisteme de Operare", "Rețele de Calculatoare", "Algebră Liniară", 
                   "Structuri de Date", "Inteligență Artificială", "Practică"]
        
        combo_materie = ttk.Combobox(top, values=materii, width=28, font=("Segoe UI", 10))
        combo_materie.pack(pady=5)

        ttk.Label(top, text="Nota (1-10):").pack(pady=5)
        entry_nota = ttk.Entry(top, width=30, font=("Segoe UI", 10))
        entry_nota.pack(pady=5)

        def salveaza_nota():
            materie = combo_materie.get().strip()
            try:
                nota = float(entry_nota.get())
                if 1 <= nota <= 10 and materie:
                    self.db.adauga_nota(self.student_selectat_id, materie, nota)
                    self.incarca_note()
                    top.destroy()
                else:
                    messagebox.showerror("Eroare", "Nota trebuie să fie între 1-10, iar materia completată!", parent=top)
            except ValueError:
                messagebox.showerror("Eroare", "Introdu o notă validă (ex: 9.5 sau 10)!", parent=top)

        tk.Button(top, text="Salvează Nota", bg="#3498DB", fg="white", relief="flat", font=("Segoe UI", 10, "bold"), 
                  command=salveaza_nota).pack(pady=15, fill=tk.X, padx=40, ipady=3)

    def popup_modifica_nota(self):
        selectie = self.tree_note.selection()
        if not selectie:
            messagebox.showwarning("Atenție", "Selectează o notă din tabelul din dreapta pentru a o modifica!")
            return

        item = self.tree_note.item(selectie[0])
        nota_id = item['values'][0]
        materie = item['values'][1]
        nota_curenta = item['values'][2]

        top = self.fereastra_popup("✏️ Modifică Notă", "300x200")

        ttk.Label(top, text=f"Materie: {materie}", font=("Segoe UI", 10, "bold")).pack(pady=(15, 5))
        ttk.Label(top, text=f"Nota curentă: {nota_curenta}").pack(pady=5)
        
        entry_nota = ttk.Entry(top, width=30, font=("Segoe UI", 10))
        entry_nota.pack(pady=5)

        def salveaza_modificarea():
            try:
                noua_nota = float(entry_nota.get())
                if 1 <= noua_nota <= 10:
                    self.db.modifica_nota(nota_id, noua_nota)
                    self.incarca_note()
                    top.destroy()
                else:
                    messagebox.showerror("Eroare", "Nota trebuie să fie între 1 și 10!", parent=top)
            except ValueError:
                messagebox.showerror("Eroare", "Introdu un număr valid!", parent=top)

        tk.Button(top, text="Actualizează", bg="#F39C12", fg="white", relief="flat", font=("Segoe UI", 10, "bold"), 
                  command=salveaza_modificarea).pack(pady=15, fill=tk.X, padx=40, ipady=3)

    def exporta_csv(self):
        fisier = filedialog.asksaveasfilename(defaultextension=".csv", 
                                              filetypes=[("Fișiere CSV", "*.csv")],
                                              title="Salvează raportul universitar")
        if not fisier: return
            
        try:
            with open(fisier, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(["ID Student", "Nume Student", "An Studiu", "Materie", "Nota", "Data Acordarii"])
                
                for student in self.db.get_studenti():
                    note = self.db.get_note(student[0])
                    if not note:
                        writer.writerow([student[0], student[1], student[2], "-", "-", "-"])
                    else:
                        for nota in note:
                            writer.writerow([student[0], student[1], student[2], nota[1], nota[2], nota[3]])
            
            messagebox.showinfo("Export Reușit", "Datele au fost salvate cu succes!")
        except Exception as e:
            messagebox.showerror("Eroare Export", f"A apărut o problemă: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CatalogApp(root)
    root.mainloop()
