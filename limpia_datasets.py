import tkinter as tk
from tkinter import filedialog, messagebox
import unicodedata
import re
from pathlib import Path

# -----------------------------
# FUNCIONES DE LIMPIEZA
# -----------------------------

def quitar_tildes(texto):
    """
    Elimina tildes y caracteres especiales.
    """
    texto = unicodedata.normalize('NFD', texto)
    texto = texto.encode('ascii', 'ignore').decode('utf-8')
    return str(texto)


def limpiar_texto(texto):
    """
    Limpia y normaliza un texto.
    """
    original = texto

    # Eliminar espacios al inicio y final
    texto = texto.strip()

    # Reemplazar múltiples espacios por uno solo
    texto = re.sub(r'\s+', ' ', texto)

    # Quitar tildes
    texto = quitar_tildes(texto)

    # Convertir formato:
    # primera letra mayúscula y resto minúscula
    texto = texto.lower().title()

    return texto, original


def cargar_dataset_oficial(ruta):
    """
    Carga dataset oficial en memoria.
    """
    datos_oficiales = set()

    with open(ruta, 'r', encoding='utf-8') as archivo:

        for linea in archivo:

            limpio, _ = limpiar_texto(linea)

            if limpio:
                datos_oficiales.add(limpio)

    return datos_oficiales


# -----------------------------
# PROCESAMIENTO PRINCIPAL
# -----------------------------

def procesar_archivos(dataset_usuario, dataset_oficial):

    datos_oficiales = cargar_dataset_oficial(dataset_oficial)

    ruta_usuario = Path(dataset_usuario)

    salida_limpia = ruta_usuario.with_name(
        ruta_usuario.stem + "_LIMPIO.txt"
    )

    salida_logs = ruta_usuario.with_name(
        ruta_usuario.stem + "_LOGS.txt"
    )

    logs = []

    # SET para eliminar duplicados
    datos_unicos = set()

    with open(dataset_usuario, 'r', encoding='utf-8') as entrada, \
         open(salida_limpia, 'w', encoding='utf-8') as limpio:

        for numero_linea, linea in enumerate(entrada, start=1):

            dato_limpio, dato_original = limpiar_texto(linea)

            # -----------------------------
            # ELIMINAR LÍNEAS VACÍAS
            # -----------------------------
            if not dato_limpio:

                logs.append(
                    f"[LÍNEA {numero_linea}] Línea vacía eliminada."
                )

                continue

            # -----------------------------
            # VALIDAR DATO
            # -----------------------------
            if dato_limpio in datos_oficiales:

                # -----------------------------
                # DETECTAR DUPLICADOS
                # -----------------------------
                if dato_limpio in datos_unicos:

                    logs.append(
                        f"[LÍNEA {numero_linea}] "
                        f"Duplicado eliminado: '{dato_limpio}'"
                    )

                    continue

                # Guardar dato único
                datos_unicos.add(dato_limpio)

                # Escribir dato limpio
                limpio.write(dato_limpio + '\n')

                # Registrar correcciones
                if dato_original.strip() != dato_limpio:

                    logs.append(
                        f"[LÍNEA {numero_linea}] "
                        f"Corregido: '{dato_original.strip()}' "
                        f"-> '{dato_limpio}'"
                    )

            else:

                logs.append(
                    f"[LÍNEA {numero_linea}] "
                    f"Dato NO válido: '{dato_original.strip()}'"
                )

    # -----------------------------
    # GUARDAR LOGS
    # -----------------------------

    with open(salida_logs, 'w', encoding='utf-8') as archivo_logs:

        archivo_logs.write(
            "===== LOGS DE LIMPIEZA =====\n\n"
        )

        if logs:

            for log in logs:
                archivo_logs.write(log + '\n')

        else:

            archivo_logs.write(
                "No se encontraron errores.\n"
            )

    return salida_limpia, salida_logs


# -----------------------------
# INTERFAZ GRÁFICA
# -----------------------------

class App:

    def __init__(self, root):

        self.root = root

        self.root.title("Limpiador de Datasets TXT")

        self.root.geometry("500x300")

        self.dataset_usuario = ""
        self.dataset_oficial = ""

        # -----------------------------
        # TÍTULO
        # -----------------------------

        titulo = tk.Label(
            root,
            text="LIMPIADOR DE DATASETS",
            font=("Arial", 16, "bold")
        )

        titulo.pack(pady=15)

        # -----------------------------
        # BOTÓN DATASET USUARIO
        # -----------------------------

        btn_usuario = tk.Button(
            root,
            text="Seleccionar Dataset a Limpiar",
            command=self.seleccionar_usuario,
            width=35,
            height=2
        )

        btn_usuario.pack(pady=10)

        # -----------------------------
        # BOTÓN DATASET OFICIAL
        # -----------------------------

        btn_oficial = tk.Button(
            root,
            text="Seleccionar Dataset Oficial",
            command=self.seleccionar_oficial,
            width=35,
            height=2
        )

        btn_oficial.pack(pady=10)

        # -----------------------------
        # BOTÓN PROCESAR
        # -----------------------------

        btn_procesar = tk.Button(
            root,
            text="Procesar Datos",
            command=self.procesar,
            bg="green",
            fg="white",
            width=35,
            height=2
        )

        btn_procesar.pack(pady=20)

    # -----------------------------
    # SELECCIONAR ARCHIVO USUARIO
    # -----------------------------

    def seleccionar_usuario(self):

        self.dataset_usuario = filedialog.askopenfilename(
            filetypes=[("Archivos TXT", "*.txt")]
        )

        if self.dataset_usuario:

            messagebox.showinfo(
                "Archivo seleccionado",
                f"Dataset seleccionado:\n\n{self.dataset_usuario}"
            )

    # -----------------------------
    # SELECCIONAR DATASET OFICIAL
    # -----------------------------

    def seleccionar_oficial(self):

        self.dataset_oficial = filedialog.askopenfilename(
            filetypes=[("Archivos TXT", "*.txt")]
        )

        if self.dataset_oficial:

            messagebox.showinfo(
                "Archivo seleccionado",
                f"Dataset oficial:\n\n{self.dataset_oficial}"
            )

    # -----------------------------
    # PROCESAR ARCHIVOS
    # -----------------------------

    def procesar(self):

        if not self.dataset_usuario or not self.dataset_oficial:

            messagebox.showerror(
                "Error",
                "Debes seleccionar ambos archivos."
            )

            return

        try:

            limpio, logs = procesar_archivos(
                self.dataset_usuario,
                self.dataset_oficial
            )

            messagebox.showinfo(
                "Proceso completado",
                f"Archivo limpio generado:\n\n{limpio}\n\n"
                f"Archivo de logs generado:\n\n{logs}"
            )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )


# -----------------------------
# EJECUCIÓN
# -----------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = App(root)

    root.mainloop()