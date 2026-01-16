import subprocess
import shutil
import datetime
import os

# Rutas
PROJECT_PATH = os.path.dirname(os.path.abspath(__file__))
BACKUP_FOLDER = os.path.join(PROJECT_PATH, "backups-dpndcs")
REQUIREMENTS_FILE = os.path.join(PROJECT_PATH, "requirements.txt")

def actualizar_dependencias():
    """Actualiza requirements.txt y hace backup automático"""
    
    print("🔄 Actualizando dependencias...")
    
    # 1. Crear carpeta de backups si no existe
    if not os.path.exists(BACKUP_FOLDER):
        os.makedirs(BACKUP_FOLDER)
        print(f"📁 Carpeta creada: {BACKUP_FOLDER}")
    
    # 2. Obtener TODAS las dependencias del sistema
    result = subprocess.run(['pip', 'freeze'], capture_output=True, text=True)
    dependencias = result.stdout
    
    # 3. Guardar en requirements.txt (proyecto)
    with open(REQUIREMENTS_FILE, 'w', encoding='utf-8') as f:
        f.write("# Dependencias del proyecto - Actualizado automáticamente\n")
        f.write("# Fecha: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n\n")
        f.write(dependencias)
        f.write("\n# tkinter - Viene con Python (instalar desde python.org)\n")
    
    print(f"✅ requirements.txt actualizado en: {REQUIREMENTS_FILE}")
    
    # 4. Crear backup con fecha
    fecha = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    backup_file = os.path.join(BACKUP_FOLDER, f"requirements_backup_{fecha}.txt")
    
    shutil.copy2(REQUIREMENTS_FILE, backup_file)
    print(f"📦 Backup guardado en: {backup_file}")
    
    # 5. Mantener solo los últimos 5 backups
    archivos = sorted([f for f in os.listdir(BACKUP_FOLDER) if f.startswith("requirements_backup")])
    if len(archivos) > 5:
        for archivo_viejo in archivos[:-5]:
            os.remove(os.path.join(BACKUP_FOLDER, archivo_viejo))
            print(f"🗑️  Eliminado backup viejo: {archivo_viejo}")
    
    print("🎯 ¡Listo! Dependencias actualizadas y respaldadas.")

if __name__ == "__main__":
    actualizar_dependencias()