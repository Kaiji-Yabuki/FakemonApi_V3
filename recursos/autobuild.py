import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import os
import sys

# CONFIGURACIÓN
CHECK_INTERVAL = 120  # 2 minutos en segundos
ULTIMO_CAMBIO = 0  # Tiempo del último cambio
HAY_CAMBIOS_PENDIENTES = False  # Indica si hay cambios sin compilar

# CARPETAS QUE DEBE IGNORAR
IGNORE_FOLDERS = ["dist", "build", "__pycache__", "slots", "Fakemon_Ch"]
IGNORE_EXTENSIONS = [".spec", ".log", ".png", ".jpg", ".jpeg"]

# RUTAS DE TU PROYECTO
BASE_DIR = r"C:\Users\okaza\Desktop\Yo\A Canal\Pokemon Chileno\Sprites Overlay"
MAIN_SCRIPT = "fakemon_editor.py"

class BuildHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        
    def on_modified(self, event):
        if not self.should_ignore(event.src_path):
            filename = os.path.basename(event.src_path)
            print(f"📁 Cambio detectado: {filename}")
            self.callback()  # Notificar que hay un cambio

    def should_ignore(self, path):
        for folder in IGNORE_FOLDERS:
            if folder in path:
                return True
        
        _, ext = os.path.splitext(path)
        return ext.lower() in IGNORE_EXTENSIONS

def compile_project():
    """Compila el proyecto a .exe"""
    print("\n" + "="*50)
    print("🔨 INICIANDO COMPILACIÓN")
    print("="*50)
    
    # Cambiar al directorio del proyecto
    os.chdir(BASE_DIR)
    
    # Comando SEGURO usando el Python actual
    python_exe = sys.executable
    
    # Comando de compilación
    build_cmd = [
        python_exe,
        "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name=fakemon_editor",
        "--workpath=build",
        "--distpath=dist",
        "--hidden-import=PIL",
        "--hidden-import=PIL.Image",
        "--hidden-import=PIL.ImageTk",
        "--hidden-import=customtkinter",
        "--hidden-import=tkinter",
        "--clean",
        MAIN_SCRIPT
    ]
    
    print(f"📋 Compilando...")
    
    try:
        # Ejecutar compilación
        result = subprocess.run(build_cmd, check=True, text=True)
        
        if result.returncode == 0:
            print("\n" + "="*50)
            print("✅ ¡COMPILACIÓN EXITOSA!")
            print("="*50)
            exe_path = os.path.join(BASE_DIR, "dist", "fakemon_editor.exe")
            print(f"📁 Ejecutable: {exe_path}")
            print(f"📏 Tamaño: {os.path.getsize(exe_path) // 1024} KB")
            print("👀 Observando nuevos cambios...")
        else:
            print(f"\n❌ Error código: {result.returncode}")
            
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error en compilación: {e}")
    except Exception as e:
        print(f"\n⚠️ Error: {e}")

if __name__ == "__main__":
    print("="*50)
    print("🚀 COMPILADOR INTELIGENTE")
    print("="*50)
    print(f"📂 Directorio: {BASE_DIR}")
    print(f"⏱️  Compila SOLO si hay cambios y pasan {CHECK_INTERVAL//60} minutos")
    print(f"🐍 Python: {sys.executable}")
    print(f"📦 PyInstaller: ", end="")
    
    # Verificar PyInstaller antes de empezar
    try:
        subprocess.run([sys.executable, "-m", "PyInstaller", "--version"], 
                      capture_output=True, check=True)
        print("✅ INSTALADO")
    except:
        print("❌ NO INSTALADO")
        print("\n💡 INSTALA primero con:")
        print(f"   {sys.executable} -m pip install pyinstaller")
        sys.exit(1)
    
    print("\n💡 CARACTERÍSTICAS:")
    print("   • NO compila si no hay cambios")
    print("   • Espera 2 minutos de inactividad")
    print("   • Solo compila cuando es necesario")
    
    print("\n👀 Observando cambios... (Ctrl+C para detener)\n")
    
    def notificar_cambio():
        """Se llama cuando se detecta un cambio"""
        global ULTIMO_CAMBIO, HAY_CAMBIOS_PENDIENTES
        ULTIMO_CAMBIO = time.time()
        HAY_CAMBIOS_PENDIENTES = True
        print(f"📝 Cambio registrado a las: {time.ctime(ULTIMO_CAMBIO)[11:19]}")
        print(f"   ⏳ Compilación en {CHECK_INTERVAL//60} minutos si no hay más cambios")
    
    # Configurar observador
    event_handler = BuildHandler(notificar_cambio)
    observer = Observer()
    observer.schedule(event_handler, BASE_DIR, recursive=True)
    observer.start()
    
    try:
        while True:
            time.sleep(30)  # Revisar cada 30 segundos
            
            # SOLO compilar si:
            # 1. Hay cambios pendientes (HAY_CAMBIOS_PENDIENTES = True)
            # 2. Han pasado 2 minutos desde el último cambio
            if HAY_CAMBIOS_PENDIENTES and ULTIMO_CAMBIO != 0:
                tiempo_sin_cambios = time.time() - ULTIMO_CAMBIO
                
                if tiempo_sin_cambios > CHECK_INTERVAL:
                    print(f"\n⏳ {CHECK_INTERVAL//60} minutos sin nuevos cambios")
                    print("   🚀 Iniciando compilación...")
                    compile_project()
                    
                    # Reiniciar el estado
                    HAY_CAMBIOS_PENDIENTES = False
                    ULTIMO_CAMBIO = 0
                
    except KeyboardInterrupt:
        print("\n\n🛑 COMPILADOR DETENIDO")
        observer.stop()
    
    observer.join()