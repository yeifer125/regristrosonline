import customtkinter as ctk
import tkinter as tk
import requests
from tkinter import messagebox

API_URL = "https://yeifercarbonato.pythonanywhere.com/registros"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class AgricolaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("📊 Sistema Agrícola")
        self.geometry("1300x700")

        self.selected_record = None        # Registro seleccionado
        self.selected_row_frame = None     # Frame de fila seleccionada
        self.previous_row_color = None     # Guardar color original de fila

        # ===== Barra Superior =====
        top_frame = ctk.CTkFrame(self, corner_radius=0)
        top_frame.pack(side="top", fill="x")

        title_label = ctk.CTkLabel(top_frame, text="📋 Registros Agrícolas", font=("Arial", 20, "bold"))
        title_label.pack(side="left", padx=20, pady=10)

        refresh_button = ctk.CTkButton(top_frame, text="🔄 Refrescar", command=self.cargar_datos)
        refresh_button.pack(side="right", padx=20)

        # ===== Buscador =====
        search_frame = ctk.CTkFrame(self, corner_radius=5)
        search_frame.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(search_frame, text="🔍 Buscar:").pack(side="left", padx=5)
        self.search_entry = ctk.CTkEntry(search_frame, width=300, placeholder_text="Escribe cultivo, lote, ingrediente, etc...")
        self.search_entry.pack(side="left", padx=5)
        search_btn = ctk.CTkButton(search_frame, text="Filtrar", command=self.cargar_datos)
        search_btn.pack(side="left", padx=5)

        # ===== Scrollable con ambos scrolls =====
        self.table_canvas = tk.Canvas(self, bg="#1f1f1f", highlightthickness=0)
        self.table_canvas.pack(side="top", fill="both", expand=True)

        self.v_scroll = tk.Scrollbar(self, orient="vertical", command=self.table_canvas.yview)
        self.v_scroll.pack(side="right", fill="y")

        self.h_scroll = tk.Scrollbar(self, orient="horizontal", command=self.table_canvas.xview)
        self.h_scroll.pack(side="bottom", fill="x")

        self.table_canvas.configure(yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)

        self.table_frame = ctk.CTkFrame(self.table_canvas)
        self.table_window = self.table_canvas.create_window((0, 0), window=self.table_frame, anchor="nw")

        self.table_frame.bind("<Configure>", lambda e: self.table_canvas.configure(
            scrollregion=self.table_canvas.bbox("all")
        ))

        # ===== Encabezados =====
        headers = ["ID", "Fecha", "Cultivo", "Lote", "Nombre Comercial", "Ingrediente Activo",
                   "Dosis", "Etapa", "Mano de obra", "Costo", "Observaciones", "Recetado por"]

        self.header_frame = ctk.CTkFrame(self.table_frame, fg_color="#333333")
        self.header_frame.pack(fill="x")
        for i, h in enumerate(headers):
            lbl = ctk.CTkLabel(self.header_frame, text=h, font=("Consolas", 12, "bold"), width=120)
            lbl.grid(row=0, column=i, padx=2, pady=2, sticky="w")

        # ===== Frame inferior con botones y total =====
        bottom_frame = ctk.CTkFrame(self, corner_radius=0)
        bottom_frame.pack(side="bottom", fill="x", pady=5, padx=10)

        # Frame para botones (izquierda)
        buttons_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        buttons_frame.pack(side="left", anchor="w")

        self.add_btn = ctk.CTkButton(buttons_frame, text="➕ Agregar", fg_color="green", command=self.agregar)
        self.add_btn.pack(side="left", padx=5, pady=10)

        self.edit_btn = ctk.CTkButton(buttons_frame, text="✏ Editar", fg_color="orange", state="disabled", command=self.editar)
        self.edit_btn.pack(side="left", padx=5, pady=10)

        self.delete_btn = ctk.CTkButton(buttons_frame, text="🗑 Eliminar", fg_color="red", state="disabled", command=self.eliminar)
        self.delete_btn.pack(side="left", padx=5, pady=10)

        # Label de total (derecha)
        self.total_label = ctk.CTkLabel(bottom_frame, text="💰 Total: 0", font=("Arial", 16, "bold"))
        self.total_label.pack(side="right", padx=10)

        self.cargar_datos()

    def cargar_datos(self):
        try:
            # Eliminar filas anteriores (excepto encabezados)
            for widget in self.table_frame.winfo_children()[1:]:
                widget.destroy()

            resp = requests.get(API_URL)
            resp.raise_for_status()
            data = resp.json()

            # Aplicar filtro si hay texto en buscador
            filtro = self.search_entry.get().strip().lower()
            if filtro:
                data = [r for r in data if any(filtro in str(v).lower() for v in r.values())]

            total = 0
            for i, r in enumerate(data):
                gasto = r.get('costo', 0) + r.get('mano_obra', 0)
                total += gasto

                bg_color = "#1f1f1f" if i % 2 == 0 else "#2c2c2c"
                row_frame = ctk.CTkFrame(self.table_frame, fg_color=bg_color)
                row_frame.pack(fill="x", pady=1)

                values = [r['id'], r['fecha'], r['cultivo'], r['lote'], r['nombre_comercial'],
                          r['ingrediente_activo'], r['dosis'], r['etapa'],
                          f"₡{r.get('mano_obra',0):,.2f}", f"₡{r.get('costo',0):,.2f}",
                          r['observaciones'], r['recetado_por']]

                for col, val in enumerate(values):
                    lbl = ctk.CTkLabel(row_frame, text=val, font=("Consolas", 11), width=120, anchor="w")
                    lbl.grid(row=0, column=col, padx=2, pady=2, sticky="w")

                # Click para seleccionar fila
                row_frame.bind("<Button-1>", lambda e, reg=r, rf=row_frame: self.seleccionar(reg, rf))
                for child in row_frame.winfo_children():
                    child.bind("<Button-1>", lambda e, reg=r, rf=row_frame: self.seleccionar(reg, rf))

            self.total_label.configure(text=f"💰 Total: ₡{total:,.2f}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar los registros:\n{e}")

    def seleccionar(self, registro, row_frame):
        """Selecciona un registro, resalta la fila y habilita botones"""
        # Restaurar color de la fila previamente seleccionada
        if self.selected_row_frame:
            self.selected_row_frame.configure(fg_color=self.previous_row_color)

        # Guardar color original de la fila actual
        self.previous_row_color = row_frame.cget("fg_color")

        # Resaltar fila actual
        row_frame.configure(fg_color="#1a73e8")  # azul resaltado
        self.selected_row_frame = row_frame
        self.selected_record = registro

        # Habilitar botones
        self.edit_btn.configure(state="normal")
        self.delete_btn.configure(state="normal")

    def agregar(self):
        self.abrir_formulario("Agregar registro")

    def editar(self):
        if not self.selected_record:
            messagebox.showwarning("Atención", "Seleccione un registro para editar.")
            return
        self.abrir_formulario("Editar registro", self.selected_record)

    def eliminar(self):
        if not self.selected_record:
            messagebox.showwarning("Atención", "Seleccione un registro para eliminar.")
            return
        confirmar = messagebox.askyesno("Eliminar", f"¿Seguro quieres eliminar el registro ID {self.selected_record['id']}?")
        if confirmar:
            try:
                resp = requests.delete(f"{API_URL}/{self.selected_record['id']}")
                resp.raise_for_status()
                messagebox.showinfo("Eliminado", "Registro eliminado correctamente.")
                self.selected_record = None
                self.selected_row_frame = None
                self.previous_row_color = None
                self.edit_btn.configure(state="disabled")
                self.delete_btn.configure(state="disabled")
                self.cargar_datos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def abrir_formulario(self, titulo, registro=None):
        form = ctk.CTkToplevel(self)
        form.title(titulo)
        form.geometry("500x600")
        form.transient(self)
        form.grab_set()

        scrollable_frame = ctk.CTkScrollableFrame(form, width=480, height=550)
        scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)

        campos = {
            "fecha": "Fecha (YYYY-MM-DD)",
            "cultivo": "Cultivo",
            "lote": "Lote",
            "nombre_comercial": "Nombre Comercial",
            "ingrediente_activo": "Ingrediente Activo",
            "dosis": "Dosis",
            "etapa": "Etapa",
            "mano_obra": "Mano de obra",
            "costo": "Costo",
            "observaciones": "Observaciones",
            "recetado_por": "Recetado por"
        }

        entries = {}
        for key, label in campos.items():
            lbl = ctk.CTkLabel(scrollable_frame, text=label)
            lbl.pack(pady=5, anchor="w", padx=10)
            ent = ctk.CTkEntry(scrollable_frame, width=400)
            ent.pack(pady=5)
            if registro:
                ent.insert(0, str(registro.get(key, "")))
            entries[key] = ent

        def guardar():
            data = {}
            for key, ent in entries.items():
                val = ent.get().strip()
                if key in ["mano_obra", "costo"]:
                    try:
                        val = float(val) if val else 0.0
                    except ValueError:
                        messagebox.showerror("Error", f"El campo {key} debe ser numérico.")
                        return
                data[key] = val

            try:
                if registro:
                    resp = requests.put(f"{API_URL}/{registro['id']}", json=data)
                else:
                    resp = requests.post(API_URL, json=data)
                resp.raise_for_status()
                messagebox.showinfo("Éxito", "Registro guardado correctamente.")
                form.destroy()
                self.cargar_datos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

        save_btn = ctk.CTkButton(scrollable_frame, text="💾 Guardar", fg_color="green", command=guardar)
        save_btn.pack(pady=20)

if __name__ == "__main__":
    app = AgricolaApp()
    app.mainloop()
