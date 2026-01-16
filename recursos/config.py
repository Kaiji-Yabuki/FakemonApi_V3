import os
import sys

def get_base_dir():
    """Obtiene la ruta base del proyecto (funciona con .exe y script)"""
    if getattr(sys, 'frozen', False):
        # Ejecutando desde .exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Ejecutando desde script (en recursos/)
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return base_path

BASE_DIR = get_base_dir()
JUEGOS_DIR = os.path.join(BASE_DIR, "juegos")
RECURSOS_DIR = os.path.join(BASE_DIR, "recursos")
CURRENT_GAME_FILE = os.path.join(BASE_DIR, "juego_actual.txt")

# Asegurar que las carpetas existan
os.makedirs(JUEGOS_DIR, exist_ok=True)

def listar_juegos():
    """Lista todos los juegos disponibles, ignorando backups-dpndcs"""
    juegos = []
    if os.path.exists(JUEGOS_DIR):
        for item in os.listdir(JUEGOS_DIR):
            if item == "backups-dpndcs":
                continue
            item_path = os.path.join(JUEGOS_DIR, item)
            sprites_path = os.path.join(item_path, "sprites")
            if os.path.isdir(item_path) and os.path.exists(sprites_path):
                juegos.append(item)
    return sorted(juegos)

def get_juego_path(juego_nombre):
    """Obtiene las rutas para un juego específico"""
    if not juego_nombre:
        return None
    juego_path = os.path.join(JUEGOS_DIR, juego_nombre)
    return {
        'path': juego_path,
        'sprites': os.path.join(juego_path, "sprites"),
        'slots': os.path.join(juego_path, "slots"),
        'equipo_final': os.path.join(juego_path, "equipo-final.png"),
        'positions': os.path.join(juego_path, "positions.json")
    }