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
        self.geometry("1200x700")

        # ===== Barra Superior =====
        top_frame = ctk.CTkFrame(self, corner_radius=0)
        top_frame.pack(side="top", fill="x")
        title_label = ctk.CTkLabel(top_frame, text="📋 Registros Agrícolas", font=("Arial", 20, "bold"))
        title_label.pack(side="left", padx=20, pady=10)
        refresh_button = ctk.CTkButton(top_frame, text="🔄 Refrescar", command=self.cargar_datos)
        refresh_button.pack(side="right", padx=20)

        # ===== Canvas con scroll para la tabla =====
        self.canvas_frame = ctk.CTkFrame(self)
        self.canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = tk.Canvas(self.canvas_frame, bg="#1f1f1f")
        self.scroll_y = tk.Scrollbar(self.canvas_frame, orient="vertical", command=self.canvas.yview)
        self.scroll_x = tk.Scrollbar(self.canvas_frame, orient="horizontal", command=self.canvas.xview)

        self.scrollable_frame = ctk.CTkFrame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scroll_y.set, xscrollcommand=self.scroll_x.set)

        self.canvas.pack(side="top", fill="both", expand=True)
        self.scroll_y.pack(side="right", fill="y")
        self.scroll_x.pack(side="bottom", fill="x")

        # ===== Encabezados de la tabla =====
        headers = ["ID", "Fecha", "Cultivo", "Lote", "Nombre Comercial", "Ingrediente Activo",
                   "Dosis", "Etapa", "Mano de obra", "Costo", "Observaciones", "Recetado por", "Editar", "Eliminar"]

        self.header_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="#333333")
        self.header_frame.pack(fill="x")
        for i, h in enumerate(headers):
            lbl = ctk.CTkLabel(self.header_frame, text=h, font=("Consolas", 12, "bold"), width=120)
            lbl.grid(row=0, column=i, padx=2, pady=2, sticky="w")

        # ===== Pie de página =====
        self.total_label = ctk.CTkLabel(self, text="💰 Total: 0", font=("Arial", 16, "bold"))
        self.total_label.pack(side="bottom", pady=5)

        # ===== Botón Agregar =====
        bottom_frame = ctk.CTkFrame(self, corner_radius=0)
        bottom_frame.pack(side="bottom", fill="x", pady=10)
        add_btn = ctk.CTkButton(bottom_frame, text="➕ Agregar", fg_color="green", command=self.agregar)
        add_btn.pack(side="left", padx=10)

        self.cargar_datos()

    def cargar_datos(self):
        try:
            # Eliminar filas anteriores (excepto encabezados)
            for widget in self.scrollable_frame.winfo_children()[1:]:
                widget.destroy()

            resp = requests.get(API_URL)
            resp.raise_for_status()
            data = resp.json()

            total = 0
            for i, r in enumerate(data):
                gasto = r.get('costo', 0) + r.get('mano_obra', 0)
                total += gasto

                bg_color = "#1f1f1f" if i % 2 == 0 else "#2c2c2c"
                row_frame = ctk.CTkFrame(self.scrollable_frame, fg_color=bg_color)
                row_frame.pack(fill="x", pady=1)

                values = [r['id'], r['fecha'], r['cultivo'], r['lote'], r['nombre_comercial'],
                          r['ingrediente_activo'], r['dosis'], r['etapa'],
                          f"₡{r.get('mano_obra',0):,.2f}", f"₡{r.get('costo',0):,.2f}",
                          r['observaciones'], r['recetado_por']]

                for col, val in enumerate(values):
                    lbl = ctk.CTkLabel(row_frame, text=val, font=("Consolas", 11), width=120, anchor="w")
                    lbl.grid(row=0, column=col, padx=2, pady=2, sticky="w")

                edit_btn = ctk.CTkButton(row_frame, text="✏", fg_color="orange", width=40,
                                         command=lambda r=r: self.editar(r))
                edit_btn.grid(row=0, column=len(values), padx=2)
                delete_btn = ctk.CTkButton(row_frame, text="🗑", fg_color="red", width=40,
                                           command=lambda r=r: self.eliminar(r))
                delete_btn.grid(row=0, column=len(values)+1, padx=2)

            self.total_label.configure(text=f"💰 Total: ₡{total:,.2f}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar los registros:\n{e}")

    def agregar(self):
        self.abrir_formulario("Agregar registro")

    def editar(self, registro):
        self.abrir_formulario("Editar registro", registro)

    def eliminar(self, registro):
        confirmar = messagebox.askyesno("Eliminar", f"¿Seguro quieres eliminar el registro ID {registro['id']}?")
        if confirmar:
            try:
                resp = requests.delete(f"{API_URL}/{registro['id']}")
                resp.raise_for_status()
                messagebox.showinfo("Eliminado", "Registro eliminado correctamente.")
                self.cargar_datos()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def abrir_formulario(self, titulo, registro=None):
        form = ctk.CTkToplevel(self)
        form.title(titulo)
        form.geometry("500x600")
        form.transient(self)
        form.grab_set()

        canvas = tk.Canvas(form)
        scroll_y = tk.Scrollbar(form, orient="vertical", command=canvas.yview)
        scrollable_frame = ctk.CTkFrame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll_y.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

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
                        val = 0.0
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
