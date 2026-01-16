import os
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageOps
import customtkinter as ctk

# Configuración de rutas
BASE_DIR = r"C:\Users\okaza\Desktop\Yo\A Canal\Pokemon Chileno\Sprites Overlay"
SPRITES_DIR = os.path.join(BASE_DIR, "Fakemon_Ch")
SLOTS_DIR = os.path.join(BASE_DIR, "slots")
OUTPUT_FILE = os.path.join(BASE_DIR, "equipo-final.png")

# TAMAÑO FIJO PARA TODOS LOS SPRITES (ajústalo según necesites)
FIXED_SIZE = 96  # 96x96 píxeles - buen tamaño para OBS

# Asegurarse que las carpetas existan
os.makedirs(SLOTS_DIR, exist_ok=True)

class SearchableCombobox:
    """ComboBox personalizado con búsqueda en tiempo real sin bloqueos"""
    def __init__(self, parent, fakemon_list, slot_idx, selection_callback):
        self.parent = parent
        self.fakemon_list = sorted(fakemon_list)
        self.slot_idx = slot_idx
        self.selection_callback = selection_callback
        
        # Frame contenedor
        self.frame = ctk.CTkFrame(parent, height=30)
        self.frame.grid_propagate(False)
        
        # Entry para búsqueda
        self.entry_var = tk.StringVar()
        self.entry = ctk.CTkEntry(self.frame, 
                                 textvariable=self.entry_var,
                                 placeholder_text=f"Slot {slot_idx + 1}",
                                 height=28)
        self.entry.pack(fill="x", padx=2, pady=2)
        
        # Crear una ventana flotante (Toplevel) para el Listbox
        self.listbox_window = tk.Toplevel(parent)
        self.listbox_window.withdraw()  # Ocultar inicialmente
        self.listbox_window.overrideredirect(True)  # Sin bordes de ventana
        self.listbox_window.configure(bg="white")
        
        # Listbox para resultados
        self.listbox = tk.Listbox(self.listbox_window, 
                                 height=8,
                                 font=("Arial", 9),
                                 bg="white",
                                 selectbackground="#3a7ebf",
                                 selectforeground="white",
                                 selectmode="single",
                                 relief="solid",
                                 borderwidth=1,
                                 activestyle="dotbox")
        
        scrollbar = tk.Scrollbar(self.listbox_window, orient="vertical")
        self.listbox.configure(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.listbox.yview)
        
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Estado
        self.is_listbox_visible = False
        self.current_filtered_list = self.fakemon_list.copy()
        self.selected_index = 0  # Para rastrear la selección actual
        
        # Bindings
        self.entry_var.trace('w', self.on_text_changed)
        self.entry.bind('<FocusIn>', self.show_listbox)
        self.entry.bind('<FocusOut>', lambda e: self.after_hide())
        self.entry.bind('<Return>', self.on_enter_pressed)
        self.entry.bind('<Escape>', self.on_escape_pressed)
        self.entry.bind('<Down>', self.on_arrow_down)
        self.entry.bind('<Up>', self.on_arrow_up)
        self.listbox.bind('<ButtonRelease-1>', self.on_listbox_select)
        self.listbox.bind('<Return>', self.on_listbox_select)
        
        # NUEVOS: Bindings para navegación con teclado en el listbox
        self.listbox.bind('<Up>', self.on_listbox_arrow_up)
        self.listbox.bind('<Down>', self.on_listbox_arrow_down)
        self.listbox.bind('<Prior>', self.on_page_up)   # Página arriba (PgUp)
        self.listbox.bind('<Next>', self.on_page_down)  # Página abajo (PgDn)
        self.listbox.bind('<Home>', self.on_home)       # Ir al inicio
        self.listbox.bind('<End>', self.on_end)         # Ir al final
        
        # Asegurar que la ventana flotante esté siempre encima
        self.listbox_window.attributes('-topmost', True)
        
    def grid(self, **kwargs):
        self.frame.grid(**kwargs)
        
    def after_hide(self):
        """Oculta el listbox después de un pequeño delay"""
        self.frame.after(200, self.hide_listbox)
        
    def on_text_changed(self, *args):
        """Cuando el texto cambia, filtra la lista"""
        search_text = self.entry_var.get().lower()
        
        if search_text:
            # Filtrar por iniciales
            self.current_filtered_list = [
                f for f in self.fakemon_list 
                if f.lower().startswith(search_text)
            ]
        else:
            self.current_filtered_list = self.fakemon_list.copy()
        
        # Actualizar listbox
        self.update_listbox()
        
        # Mostrar listbox si hay texto
        if search_text and self.current_filtered_list:
            self.show_listbox()
        elif not search_text:
            self.hide_listbox()
    
    def update_listbox(self):
        """Actualiza el contenido del listbox"""
        self.listbox.delete(0, tk.END)
        
        for item in self.current_filtered_list[:50]:  # Limitar a 50 resultados
            self.listbox.insert(tk.END, item)
            
        # Si hay elementos, ajustar el tamaño de la ventana
        if self.current_filtered_list:
            item_count = min(len(self.current_filtered_list), 8)
            self.listbox.configure(height=item_count)
            
            # Restablecer selección al primer elemento
            self.selected_index = 0
            self.listbox.selection_set(0)
            self.listbox.see(0)
    
    def show_listbox(self, event=None):
        """Muestra el listbox debajo del entry"""
        if not self.current_filtered_list:
            return
            
        self.is_listbox_visible = True
        
        # Obtener posición absoluta del entry
        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height()
        
        # Configurar y mostrar la ventana flotante
        self.listbox_window.deiconify()  # Mostrar ventana
        
        # Calcular alto necesario
        item_count = min(len(self.current_filtered_list), 8)
        item_height = 20  # Altura aproximada de cada item
        window_height = item_count * item_height + 4  # +4 para bordes
        
        self.listbox_window.geometry(f"{self.entry.winfo_width()}x{window_height}+{x}+{y}")
        
        # Seleccionar primer elemento
        if self.current_filtered_list:
            self.selected_index = 0
            self.listbox.selection_set(0)
            self.listbox.see(0)
    
    def hide_listbox(self, event=None):
        """Oculta el listbox"""
        if self.is_listbox_visible:
            self.listbox_window.withdraw()
            self.is_listbox_visible = False
    
    # ===== NUEVOS MÉTODOS PARA NAVEGACIÓN =====
    
    def on_arrow_down(self, event):
        """Flecha abajo en el Entry - mueve selección hacia abajo"""
        if self.is_listbox_visible and self.current_filtered_list:
            self.move_selection(1)  # Mover hacia abajo
        elif self.current_filtered_list:
            self.show_listbox()
        return "break"
    
    def on_arrow_up(self, event):
        """Flecha arriba en el Entry - mueve selección hacia arriba"""
        if self.is_listbox_visible and self.current_filtered_list:
            self.move_selection(-1)  # Mover hacia arriba
        return "break"
    
    def move_selection(self, direction):
        """Mueve la selección en la dirección especificada (+1 abajo, -1 arriba)"""
        if not self.current_filtered_list:
            return
            
        # Calcular nuevo índice
        new_index = self.selected_index + direction
        
        # Limitar al rango válido
        new_index = max(0, min(new_index, len(self.current_filtered_list) - 1))
        
        # Actualizar selección
        self.selected_index = new_index
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(new_index)
        self.listbox.see(new_index)
    
    def on_listbox_arrow_up(self, event):
        """Flecha arriba en el Listbox"""
        self.move_selection(-1)
        return "break"
    
    def on_listbox_arrow_down(self, event):
        """Flecha abajo en el Listbox"""
        self.move_selection(1)
        return "break"
    
    def on_page_up(self, event):
        """Página arriba (PgUp) - sube 5 elementos"""
        if self.current_filtered_list:
            self.move_selection(-5)
        return "break"
    
    def on_page_down(self, event):
        """Página abajo (PgDn) - baja 5 elementos"""
        if self.current_filtered_list:
            self.move_selection(5)
        return "break"
    
    def on_home(self, event):
        """Home - va al primer elemento"""
        if self.current_filtered_list:
            self.selected_index = 0
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(0)
            self.listbox.see(0)
        return "break"
    
    def on_end(self, event):
        """End - va al último elemento"""
        if self.current_filtered_list:
            self.selected_index = len(self.current_filtered_list) - 1
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(self.selected_index)
            self.listbox.see(self.selected_index)
        return "break"
    
    # ===== FIN NUEVOS MÉTODOS =====
    
    def on_enter_pressed(self, event):
        """Cuando se presiona Enter - selecciona el elemento destacado"""
        if self.current_filtered_list:
            # Usar el índice seleccionado actualmente
            if 0 <= self.selected_index < len(self.current_filtered_list):
                selected = self.current_filtered_list[self.selected_index]
                self.entry_var.set(selected)
                self.selection_callback(self.slot_idx, selected)
                self.hide_listbox()
        return "break"
    
    def on_escape_pressed(self, event):
        """Cuando se presiona Escape"""
        self.entry_var.set("")
        self.hide_listbox()
        return "break"
    
    def on_listbox_select(self, event):
        """Cuando se selecciona un elemento del listbox"""
        selection = self.listbox.curselection()
        if selection:
            self.selected_index = selection[0]
            selected = self.listbox.get(selection[0])
            self.entry_var.set(selected)
            self.selection_callback(self.slot_idx, selected)
            self.hide_listbox()
        return "break"
    
    def get(self):
        """Obtiene el valor actual"""
        return self.entry_var.get()
    
    def set(self, value):
        """Establece un valor"""
        self.entry_var.set(value)

class FakemonEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # CONFIGURACIÓN DE LA VENTANA PRINCIPAL
        self.title("Editor de Equipo Fakemon")
        self.geometry("800x400")
        self.minsize(700, 300)
        
        # Configurar la ventana principal
        self.grid_rowconfigure(0, weight=0)
        self.grid_columnconfigure(0, weight=1)
        
        # Cargar nombres de Fakemons
        self.full_fakemon_list = [f for f in os.listdir(SPRITES_DIR) 
                                 if f.lower().endswith(('.png', '.jpg'))]
        
        # Frame principal
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=15, pady=15, sticky="new")
        
        # Configurar el main_frame
        self.main_frame.grid_rowconfigure(0, weight=0)
        self.main_frame.grid_rowconfigure(1, weight=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        
        # Frame para el equipo
        self.team_frame = ctk.CTkFrame(self.main_frame, height=180)
        self.team_frame.grid(row=0, column=0, padx=5, pady=10, sticky="new")
        self.team_frame.grid_propagate(False)
        
        # Configurar el team_frame para 6 columnas uniformes
        for i in range(6):
            self.team_frame.grid_columnconfigure(i, weight=1, uniform="slot")
        self.team_frame.grid_rowconfigure(0, weight=0)
        self.team_frame.grid_rowconfigure(1, weight=0)
        
        # Crear 6 slots con nuestro ComboBox personalizado
        self.slots = []
        self.search_boxes = []
        
        for i in range(6):
            # Frame para cada slot
            slot_container = ctk.CTkFrame(self.team_frame, height=130)
            slot_container.grid(row=0, column=i, padx=5, pady=5, sticky="new")
            slot_container.grid_propagate(False)
            slot_container.grid_rowconfigure(0, weight=0)
            slot_container.grid_columnconfigure(0, weight=1)
            
            # Slot (imagen)
            slot = ctk.CTkLabel(slot_container, text=f"Slot {i+1}", 
                              fg_color="gray20", corner_radius=10,
                              height=120)
            slot.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
            self.slots.append(slot)
            
            # Crear nuestro ComboBox personalizado
            search_box = SearchableCombobox(
                parent=self.team_frame,
                fakemon_list=self.full_fakemon_list,
                slot_idx=i,
                selection_callback=self.on_fakemon_selected
            )
            search_box.grid(row=1, column=i, padx=5, pady=(2, 5), sticky="ew")
            self.search_boxes.append(search_box)
        
        # Frame para el botón
        self.button_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent", height=50)
        self.button_frame.grid(row=1, column=0, pady=(5, 0), sticky="ew")
        self.button_frame.grid_propagate(False)
        self.button_frame.grid_columnconfigure(0, weight=1)
        
        # Botón
        self.save_btn = ctk.CTkButton(self.button_frame, 
                                     text="Guardar Equipo", 
                                     command=self.save_team,
                                     font=("Arial", 12),
                                     height=30)
        self.save_btn.grid(row=0, column=0, pady=5)
        
        # Bind para redimensionamiento
        self.bind("<Configure>", self.on_window_resize)
        
        # Estado inicial
        self.current_image_size = 100
        
        # Primer redimensionamiento
        self.after(100, self.update_images_size)
    
    def on_window_resize(self, event):
        if event.widget == self:
            self.after(50, self.update_images_size)
    
    def update_images_size(self):
        team_frame_width = self.team_frame.winfo_width()
        
        if team_frame_width > 100:
            new_size = max(50, (team_frame_width - 60) // 6)
            new_size = min(new_size, 150)
            
            if new_size != self.current_image_size:
                self.current_image_size = new_size
                
                for i, slot in enumerate(self.slots):
                    if hasattr(slot, 'original_image_path'):
                        self.load_and_resize_image(i, slot.original_image_path)
    
    def load_and_resize_image(self, slot_idx, image_path):
        try:
            img = Image.open(image_path)
            img.thumbnail((self.current_image_size, self.current_image_size), 
                         Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.slots[slot_idx].configure(image=photo, text="")
            self.slots[slot_idx].image = photo
            self.slots[slot_idx].original_image_path = image_path
        except Exception as e:
            print(f"Error al cargar {image_path}: {e}")
    
    def on_fakemon_selected(self, slot_idx, fakemon_name):
        """Cuando se selecciona un Fakemon desde nuestro ComboBox personalizado"""
        img_path = os.path.join(SPRITES_DIR, fakemon_name)
        
        if os.path.exists(img_path):
            self.load_and_resize_image(slot_idx, img_path)
        else:
            print(f"¡Archivo no encontrado! {img_path}")
            # Limpiar el campo si no se encuentra
            self.search_boxes[slot_idx].set("")
    
    def resize_to_fixed_size(self, image_path):
        """Redimensiona una imagen a tamaño fijo - VERSIÓN MEJORADA"""
        try:
            img = Image.open(image_path)
            
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # PRIMERO: Recortar espacio transparente excesivo
            bbox = img.getbbox()
            if bbox:
                img = img.crop(bbox)
            
            # Obtener dimensiones después del recorte
            width, height = img.size
            
            # SEGUNDO: Escalar basado en el lado MÁS GRANDE (para que los pequeños se agranden más)
            if width > height:
                # Sprite más ancho que alto
                new_width = FIXED_SIZE
                new_height = int(height * (FIXED_SIZE / width))
            else:
                # Sprite más alto que ancho o cuadrado
                new_height = FIXED_SIZE
                new_width = int(width * (FIXED_SIZE / height))
            
            # TERCERO: Si aún es muy pequeño, escalar más agresivamente
            min_size_threshold = int(FIXED_SIZE * 0.75)  # 75% del tamaño máximo
            
            if new_width < min_size_threshold or new_height < min_size_threshold:
                # Calcular factor de escala para alcanzar al menos el umbral mínimo
                if width > height:
                    # Escalar por ancho hasta el umbral
                    scale_factor = min_size_threshold / new_width
                else:
                    # Escalar por alto hasta el umbral
                    scale_factor = min_size_threshold / new_height
                
                new_width = int(new_width * scale_factor)
                new_height = int(new_height * scale_factor)
                
                # Limitar tamaño máximo
                new_width = min(new_width, FIXED_SIZE)
                new_height = min(new_height, FIXED_SIZE)
            
            # CUARTO: Redimensionar con alta calidad
            resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # QUINTO: Crear imagen final con fondo transparente
            final_img = Image.new('RGBA', (FIXED_SIZE, FIXED_SIZE), (0, 0, 0, 0))
            
            # Centrar el sprite
            x_offset = (FIXED_SIZE - new_width) // 2
            y_offset = (FIXED_SIZE - new_height) // 2
            
            final_img.paste(resized_img, (x_offset, y_offset), resized_img)
            
            return final_img
            
        except Exception as e:
            print(f"Error redimensionando {image_path}: {e}")
            return None
                            
    def save_team(self):
        """Guarda cada slot individualmente y el equipo completo"""
        total_width = FIXED_SIZE * 6
        total_height = FIXED_SIZE
        
        team_img = Image.new("RGBA", (total_width, total_height), (0, 0, 0, 0))
        
        slots_saved = 0
        
        print(f"\n🔍 VERIFICANDO SLOTS (deberían ser 6): {len(self.slots)} slots encontrados")
        
        for i, slot in enumerate(self.slots):
            print(f"  Slot {i+1}: ", end="")
            
            if hasattr(slot, 'original_image_path'):
                print(f"✓ Tiene imagen: {os.path.basename(slot.original_image_path)}")
                try:
                    resized_image = self.resize_to_fixed_size(slot.original_image_path)
                    
                    if resized_image:
                        # VERIFICAR TAMAÑO
                        if resized_image.size != (FIXED_SIZE, FIXED_SIZE):
                            print(f"    ADVERTENCIA: Tamaño {resized_image.size}, forzando {FIXED_SIZE}x{FIXED_SIZE}")
                            resized_image = resized_image.resize((FIXED_SIZE, FIXED_SIZE), 
                                                                Image.Resampling.LANCZOS)
                        
                        slot_path = os.path.join(SLOTS_DIR, f"slot_{i+1}.png")
                        resized_image.save(slot_path, "PNG", optimize=True)
                        
                        # VERIFICAR que el archivo se guardó
                        if os.path.exists(slot_path):
                            team_img.paste(resized_image, (i * FIXED_SIZE, 0), resized_image)
                            slots_saved += 1
                            print(f"    ✓ Guardado: {slot_path}")
                        else:
                            print(f"    ✗ ERROR: No se pudo guardar {slot_path}")
                except Exception as e:
                    print(f"    ✗ Error: {e}")
            else:
                print("✗ Sin imagen seleccionada")
        
        print(f"\n📊 RESULTADO: {slots_saved}/6 slots guardados exitosamente")
        
        if slots_saved > 0:
            team_img.save(OUTPUT_FILE, "PNG", optimize=True)
            
            # VERIFICAR ARCHIVOS GUARDADOS
            print("\n📁 VERIFICANDO ARCHIVOS EN CARPETA 'slots':")
            for i in range(1, 7):
                slot_path = os.path.join(SLOTS_DIR, f"slot_{i}.png")
                if os.path.exists(slot_path):
                    img = Image.open(slot_path)
                    print(f"  Slot {i}: ✓ {img.size[0]}x{img.size[1]} px")
                    img.close()
                else:
                    print(f"  Slot {i}: ✗ NO EXISTE")
            
            print("\n" + "="*50)
            print(f"✅ ¡EQUIPO GUARDADO!")
            print("="*50)
            print(f"📁 Slots guardados: {slots_saved}/6 en '{SLOTS_DIR}'")
            print(f"📁 Equipo completo: '{OUTPUT_FILE}'")
            print(f"📐 Tamaño: {FIXED_SIZE}x{FIXED_SIZE} px por sprite")
            print("="*50)
            
            self.save_btn.configure(text="¡Guardado! ✓", 
                                  fg_color="green", hover_color="dark green")
            self.after(2000, lambda: self.save_btn.configure(
                text="Guardar Equipo", 
                fg_color=["#3a7ebf", "#1f538d"]))
        else:
            print("\n⚠️ No se guardó ningún Fakemon")

if __name__ == "__main__":
    app = FakemonEditor()
    app.mainloop()