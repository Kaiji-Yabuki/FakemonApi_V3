import os
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import customtkinter as ctk

# ===== CONFIGURACIÓN DE RUTAS (AJUSTA ESTO) =====
SPRITES_DIR = r"D:\Yo\Imagenes varias\imágenes\memes\A canal HMG\Pokemon Chileno\Sprites Overlay\Fakemon_Ch"
TEAM_TEMPLATE = r"D:\Yo\FakemonEditor\plantilla-equipo.png"  # Ruta de tu plantilla (si no tienes, déjala como None)
OUTPUT_FILE = r"D:\Yo\FakemonEditor\equipo-final.png"  # Ruta donde se guardará el equipo

# ===== INTERFAZ GRÁFICA =====
class FakemonEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Editor de Equipo Fakemon")
        self.geometry("900x500")
        
        # Configura el grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Título
        self.label = ctk.CTkLabel(self, text="Arrastra Fakemons a los slots", font=("Arial", 16))
        self.label.grid(row=0, column=0, pady=10)
        
        # Frame para el equipo (6 slots)
        self.team_frame = ctk.CTkFrame(self)
        self.team_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        # Crear 6 slots (arrastrables)
        self.slots = []
        for i in range(6):
            slot = tk.Label(self.team_frame, text=f"Slot {i+1}", bg="#333", fg="white", 
                            width=100, height=100, relief="solid", borderwidth=2)
            slot.grid(row=0, column=i, padx=5, pady=5)
            slot.drop_target_register(tk.DND_FILES)
            slot.dnd_bind('<<Drop>>', lambda e, idx=i: self.on_drop(e, idx))
            self.slots.append(slot)
        
        # Botón para guardar equipo
        self.save_btn = ctk.CTkButton(self, text="Guardar Equipo", command=self.save_team)
        self.save_btn.grid(row=2, column=0, pady=20)
        
        # Lista de Fakemons disponibles (scrollable)
        self.scroll_frame = ctk.CTkScrollableFrame(self, width=200, height=300)
        self.scroll_frame.grid(row=1, column=1, padx=10, pady=10, sticky="ns")
        
        # Cargar sprites de tu ruta
        self.load_sprites()
    
    def load_sprites(self):
        """Carga los sprites desde tu carpeta Fakemon_Ch"""
        for filename in os.listdir(SPRITES_DIR):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(SPRITES_DIR, filename)
                try:
                    img = Image.open(img_path)
                    img.thumbnail((80, 80))
                    photo = ImageTk.PhotoImage(img)
                    
                    label = tk.Label(self.scroll_frame, image=photo, bg="#222")
                    label.image = photo
                    label.pack(pady=2)
                    label.drag_source_register(tk.DND_FILES)
                    label.dnd_bind('<<DragInitCmd>>', lambda e, path=img_path: self.on_drag_init(e, path))
                except Exception as e:
                    print(f"Error al cargar {filename}: {e}")
    
    def on_drag_init(self, event, img_path):
        """Inicia el drag-and-drop"""
        event.data = img_path  # Ruta de la imagen
    
    def on_drop(self, event, slot_idx):
        """Actualiza el slot con el Fakemon soltado"""
        img_path = event.data
        try:
            img = Image.open(img_path)
            img.thumbnail((100, 100))
            photo = ImageTk.PhotoImage(img)
            
            self.slots[slot_idx].configure(image=photo, text="")
            self.slots[slot_idx].image = photo
        except Exception as e:
            print(f"Error al cargar {img_path}: {e}")
    
    def save_team(self):
        """Combina los 6 Fakemons en una imagen para OBS"""
        if TEAM_TEMPLATE:
            team_img = Image.open(TEAM_TEMPLATE)
        else:
            team_img = Image.new("RGBA", (600, 100), (0, 0, 0, 0))  # Plantilla vacía
        
        for i, slot in enumerate(self.slots):
            if hasattr(slot, 'image'):
                fakemon_img = ImageTk.getimage(slot.image)
                team_img.paste(fakemon_img, (i * 100, 0))  # Ajusta posición (x, y)
        
        team_img.save(OUTPUT_FILE)
        print(f"¡Equipo guardado en {OUTPUT_FILE}!")

# ===== EJECUTAR LA APLICACIÓN =====
if __name__ == "__main__":
    app = FakemonEditor()
    app.mainloop()