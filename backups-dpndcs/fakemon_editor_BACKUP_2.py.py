import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import customtkinter as ctk

# Configuración de rutas (¡ajusta esto!)
SPRITES_DIR = r"D:\Yo\Imagenes varias\imágenes\memes\A canal HMG\Pokemon Chileno\Sprites Overlay\Fakemon_Ch"
OUTPUT_FILE = r"D:\Yo\FakemonEditor\equipo-final.png"

class FakemonEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Editor de Equipo Fakemon")
        self.geometry("900x500")
        
        # Cargar nombres de Fakemons
        self.fakemon_list = [f for f in os.listdir(SPRITES_DIR) if f.lower().endswith(('.png', '.jpg'))]
        
        # Frame para el equipo (6 slots)
        self.team_frame = ctk.CTkFrame(self)
        self.team_frame.pack(pady=20)
        
        # Crear 6 slots con Combobox
        self.slots = []
        self.comboboxes = []
        for i in range(6):
            # Slot (imagen)
            slot = ctk.CTkLabel(self.team_frame, text=f"Slot {i+1}", width=100, height=100)
            slot.grid(row=0, column=i, padx=5)
            self.slots.append(slot)
            
            # Combobox (lista desplegable)
            cb = ttk.Combobox(self.team_frame, values=self.fakemon_list, state="readonly")
            cb.grid(row=1, column=i, padx=5)
            cb.bind("<<ComboboxSelected>>", lambda e, idx=i: self.on_fakemon_selected(e, idx))
            self.comboboxes.append(cb)
        
        # Botón para guardar
        self.save_btn = ctk.CTkButton(self, text="Guardar Equipo", command=self.save_team)
        self.save_btn.pack(pady=20)
    
    def on_fakemon_selected(self, event, slot_idx):
        """Cuando se selecciona un Fakemon en el Combobox"""
        selected = self.comboboxes[slot_idx].get()
        img_path = os.path.join(SPRITES_DIR, selected)
        
        try:
            img = Image.open(img_path)
            img.thumbnail((100, 100))
            photo = ImageTk.PhotoImage(img)
            self.slots[slot_idx].configure(image=photo, text="")
            self.slots[slot_idx].image = photo
        except Exception as e:
            print(f"Error al cargar {selected}: {e}")
    
    def save_team(self):
        """Guarda el equipo como imagen única"""
        team_img = Image.new("RGBA", (600, 100), (0, 0, 0, 0))  # Fondo transparente
        
        for i, slot in enumerate(self.slots):
            if hasattr(slot, 'image'):
                fakemon_img = ImageTk.getimage(slot.image)
                team_img.paste(fakemon_img, (i * 100, 0))
        
        team_img.save(OUTPUT_FILE)
        print(f"¡Equipo guardado en {OUTPUT_FILE}!")

if __name__ == "__main__":
    app = FakemonEditor()
    app.mainloop()