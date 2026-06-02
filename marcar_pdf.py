"""
Marcador PDF IESS
=================
Herramienta para resaltar/marcar nombres de empleados
en documentos PDF consolidados del IESS.

Funciona en Windows y Linux con interfaz gráfica moderna.
"""

import fitz
import os
import threading
from typing import List, Dict, Optional, Callable

import customtkinter as ctk
from tkinter import filedialog, messagebox


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class MarcadorPDF:
    """Busca nombres en un PDF y los resalta con amarillo."""

    def __init__(self, archivo_pdf: str):
        self.archivo_pdf = archivo_pdf
        self.nombres_marcados: List[Dict] = []
        self.nombres_no_encontrados: List[str] = []
        self.errores: List[str] = []

    @staticmethod
    def normalizar_texto(texto: str) -> str:
        return ' '.join(texto.upper().split())

    def buscar_y_marcar(
        self,
        nombres_buscar: List[str],
        archivo_salida: str,
        callback_progreso: Optional[Callable[[str], None]] = None
    ) -> Optional[Dict]:
        try:
            doc = fitz.open(self.archivo_pdf)
            nombres_normalizados = [self.normalizar_texto(n) for n in nombres_buscar]
            nombres_encontrados_set = set()

            if callback_progreso:
                callback_progreso(f"Iniciando búsqueda de {len(nombres_buscar)} nombres...")

            for num_pagina in range(len(doc)):
                pagina = doc[num_pagina]

                if callback_progreso and num_pagina % 5 == 0:
                    callback_progreso(f"Procesando página {num_pagina + 1} de {len(doc)}...")

                for idx, nombre_buscar in enumerate(nombres_normalizados):
                    nombre_original = nombres_buscar[idx]
                    areas_texto = pagina.search_for(nombre_buscar)

                    if not areas_texto:
                        palabras = nombre_buscar.split()
                        if len(palabras) >= 2:
                            areas_texto = pagina.search_for(' '.join(palabras[:2]))

                    if areas_texto:
                        for area in areas_texto:
                            highlight = pagina.add_highlight_annot(area)
                            highlight.set_colors(stroke=[1, 1, 0])
                            highlight.update()

                        if nombre_original not in nombres_encontrados_set:
                            nombres_encontrados_set.add(nombre_original)
                            self.nombres_marcados.append({
                                'nombre': nombre_original,
                                'pagina': num_pagina + 1,
                                'areas': len(areas_texto)
                            })

            for nombre in nombres_buscar:
                if nombre not in nombres_encontrados_set:
                    self.nombres_no_encontrados.append(nombre)

            doc.save(archivo_salida)
            doc.close()

            return {
                'total_buscar': len(nombres_buscar),
                'total_encontrados': len(self.nombres_marcados),
                'total_no_encontrados': len(self.nombres_no_encontrados),
                'marcados': self.nombres_marcados[:],
                'no_encontrados': self.nombres_no_encontrados[:],
                'errores': self.errores[:]
            }

        except Exception as e:
            self.errores.append(f"Error al procesar el PDF: {str(e)}")
            return None

    def generar_reporte(self, estadisticas: Dict, archivo_reporte: str):
        if not estadisticas:
            return
        with open(archivo_reporte, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("REPORTE DE MARCADO DE PDF - IESS CONSOLIDADO DE PLANILLAS\n")
            f.write("=" * 80 + "\n\n")
            f.write("RESUMEN GENERAL:\n")
            f.write("-" * 80 + "\n")
            f.write(f"Total de nombres a buscar:    {estadisticas['total_buscar']}\n")
            f.write(f"Total encontrados: {estadisticas['total_encontrados']}\n")
            f.write(f"Total NO encontrados: {estadisticas['total_no_encontrados']}\n")
            if estadisticas['total_buscar'] > 0:
                pct = (estadisticas['total_encontrados'] / estadisticas['total_buscar']) * 100
                f.write(f"Porcentaje de exito: {pct:.2f}%\n")
            f.write("=" * 80 + "\n\n")
            if estadisticas['marcados']:
                f.write("NOMBRES MARCADOS:\n")
                f.write("-" * 80 + "\n")
                for i, item in enumerate(estadisticas['marcados'], 1):
                    f.write(f"{i}. {item['nombre']}\n")
                    f.write(f"   Pagina: {item['pagina']}, Coincidencias: {item['areas']}\n\n")
            if estadisticas['no_encontrados']:
                f.write("NO ENCONTRADOS:\n")
                f.write("-" * 80 + "\n")
                for i, nombre in enumerate(estadisticas['no_encontrados'], 1):
                    f.write(f"{i}. {nombre}\n")
            if estadisticas['errores']:
                f.write("ERRORES:\n")
                f.write("-" * 80 + "\n")
                for err in estadisticas['errores']:
                    f.write(f"- {err}\n")
            f.write("=" * 80 + "\n")


class MarcadorPDFApp:
    """Aplicacion de escritorio con interfaz moderna."""

    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Marcador PDF IESS")
        self.window.geometry("850x750")
        self.window.minsize(650, 600)

        self.pdf_entrada: Optional[str] = None
        self.pdf_salida: Optional[str] = None
        self.procesando = False

        self._setup_ui()

    def _setup_ui(self):
        main = ctk.CTkFrame(self.window)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            main, text="Marcador PDF IESS",
            font=ctk.CTkFont(size=26, weight="bold")
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            main, text="Consolidado de Planillas",
            font=ctk.CTkFont(size=13)
        ).pack(pady=(0, 20))

        ctk.CTkLabel(
            main, text="Pegue los nombres a marcar (uno por linea):",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(0, 5))

        self.names_text = ctk.CTkTextbox(main, height=200, font=ctk.CTkFont(size=12))
        self.names_text.pack(fill="x", pady=(0, 15))

        frm_in = ctk.CTkFrame(main)
        frm_in.pack(fill="x", pady=(0, 8))

        ctk.CTkButton(
            frm_in, text="Seleccionar PDF de entrada",
            command=self._sel_entrada
        ).pack(side="left", padx=(0, 10))

        self.lbl_entrada = ctk.CTkLabel(
            frm_in, text="Ningun archivo seleccionado",
            text_color="gray"
        )
        self.lbl_entrada.pack(side="left", fill="x", expand=True)

        frm_out = ctk.CTkFrame(main)
        frm_out.pack(fill="x", pady=(0, 15))

        ctk.CTkButton(
            frm_out, text="Seleccionar destino del PDF",
            command=self._sel_salida
        ).pack(side="left", padx=(0, 10))

        self.lbl_salida = ctk.CTkLabel(
            frm_out, text="No se ha especificado un destino",
            text_color="gray"
        )
        self.lbl_salida.pack(side="left", fill="x", expand=True)

        self.btn_procesar = ctk.CTkButton(
            main, text="Procesar PDF",
            font=ctk.CTkFont(size=15, weight="bold"),
            height=42, command=self._procesar
        )
        self.btn_procesar.pack(pady=(0, 15))

        ctk.CTkLabel(
            main, text="Resultados:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", pady=(0, 5))

        self.results_text = ctk.CTkTextbox(main, font=ctk.CTkFont(size=12))
        self.results_text.pack(fill="both", expand=True)

    def _sel_entrada(self):
        archivo = filedialog.askopenfilename(
            title="Seleccionar PDF de entrada",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            self.pdf_entrada = archivo
            self.lbl_entrada.configure(text=os.path.basename(archivo), text_color=("white", "white"))

    def _sel_salida(self):
        inicial = "iessPdf_marcado.pdf"
        if self.pdf_entrada:
            inicial = os.path.splitext(os.path.basename(self.pdf_entrada))[0] + "_marcado.pdf"
        archivo = filedialog.asksaveasfilename(
            title="Guardar PDF marcado como",
            initialfile=inicial,
            defaultextension=".pdf",
            filetypes=[("Archivos PDF", "*.pdf"), ("Todos los archivos", "*.*")]
        )
        if archivo:
            self.pdf_salida = archivo
            self.lbl_salida.configure(text=os.path.basename(archivo), text_color=("white", "white"))

    def _log(self, msg: str):
        self.results_text.insert("end", msg + "\n")
        self.results_text.see("end")
        self.window.update_idletasks()

    def _procesar_completado(self, stats, archivo_reporte):
        self.btn_procesar.configure(state="normal", text="Procesar PDF")
        self.procesando = False

        if stats is None:
            self._log("\nERROR: No se pudo procesar el PDF.")
            messagebox.showerror("Error", "Ocurrio un error al procesar el PDF.")
            return

        self._log(f"\nPDF marcado guardado en: {os.path.basename(self.pdf_salida)}")
        self._log(f"Reporte guardado en: {os.path.basename(archivo_reporte)}")
        self._log(f"\nRESULTADOS:")
        self._log(f"  Nombres encontrados: {stats['total_encontrados']}/{stats['total_buscar']}")

        if stats['total_no_encontrados'] > 0:
            self._log(f"  Nombres NO encontrados: {stats['total_no_encontrados']}")
            self._log("\nNombres no encontrados:")
            for n in stats['no_encontrados']:
                self._log(f"  - {n}")
        else:
            self._log("  Todos los nombres fueron marcados!")

        messagebox.showinfo(
            "Proceso completado",
            f"PDF marcado guardado exitosamente.\n\n"
            f"Encontrados: {stats['total_encontrados']}/{stats['total_buscar']}\n"
            f"No encontrados: {stats['total_no_encontrados']}"
        )

    def _procesar_worker(self, nombres, archivo_salida):
        try:
            marcador = MarcadorPDF(self.pdf_entrada)
            stats = marcador.buscar_y_marcar(
                nombres, archivo_salida,
                callback_progreso=lambda msg: self.window.after(0, self._log, msg)
            )

            directorio = os.path.dirname(archivo_salida)
            nombre_base = os.path.splitext(os.path.basename(archivo_salida))[0]
            archivo_reporte = os.path.join(directorio, f"{nombre_base}_reporte.txt")
            marcador.generar_reporte(stats, archivo_reporte)

            self.window.after(0, self._procesar_completado, stats, archivo_reporte)

        except Exception as e:
            self.window.after(0, lambda: self._log(f"\nERROR: {str(e)}"))
            self.window.after(0, lambda: self.btn_procesar.configure(state="normal", text="Procesar PDF"))
            self.window.after(0, lambda: setattr(self, 'procesando', False))

    def _procesar(self):
        if self.procesando:
            return

        nombres_texto = self.names_text.get("1.0", "end").strip()
        if not nombres_texto:
            messagebox.showwarning("Sin nombres", "Pegue al menos un nombre para buscar.")
            return

        if not self.pdf_entrada:
            messagebox.showwarning("Sin PDF", "Seleccione un archivo PDF de entrada.")
            return

        if not self.pdf_salida:
            messagebox.showwarning("Sin destino", "Seleccione donde guardar el PDF marcado.")
            return

        nombres = [
            line.strip() for line in nombres_texto.splitlines()
            if line.strip() and not line.strip().startswith('#')
        ]

        if not nombres:
            messagebox.showwarning("Sin nombres", "No se encontraron nombres validos.")
            return

        self.procesando = True
        self.btn_procesar.configure(state="disabled", text="Procesando...")
        self.results_text.delete("1.0", "end")
        self._log(f"Iniciando busqueda de {len(nombres)} nombres...")

        thread = threading.Thread(
            target=self._procesar_worker,
            args=(nombres, self.pdf_salida),
            daemon=True
        )
        thread.start()

    def run(self):
        self.window.mainloop()


if __name__ == "__main__":
    app = MarcadorPDFApp()
    app.run()
