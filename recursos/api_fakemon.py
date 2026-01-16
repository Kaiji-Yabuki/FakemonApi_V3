from flask import Flask, send_file, render_template, request, redirect, url_for, jsonify
import os
import sys

# Configurar la ruta para importar config
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Ahora podemos importar config
try:
    from config import *
except ImportError:
    # Si falla, definir rutas manualmente
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    JUEGOS_DIR = os.path.join(BASE_DIR, "juegos")
    RECURSOS_DIR = os.path.join(BASE_DIR, "recursos")
    TEMPLATES_DIR = os.path.join(RECURSOS_DIR, "templates")
    CURRENT_GAME_FILE = os.path.join(BASE_DIR, "juego_actual.txt")
    
    def listar_juegos():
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

app = Flask(__name__, template_folder=TEMPLATES_DIR)

def get_current_game():
    """Lee el juego actual del archivo"""
    if os.path.exists(CURRENT_GAME_FILE):
        try:
            with open(CURRENT_GAME_FILE, 'r', encoding='utf-8') as f:
                game = f.read().strip()
                if game and game != "Selecciona un juego...":
                    return game
        except:
            pass
    return None

def get_images_folder():
    """Obtiene la carpeta de imágenes del juego actual"""
    game = get_current_game()
    if game:
        juego_info = get_juego_path(game)
        return juego_info['sprites']
    return None

@app.route('/')
def index():
    return redirect('/panel')

@app.route('/current_game')
def current_game():
    """Endpoint para obtener el juego actual"""
    game = get_current_game()
    return jsonify({"game": game, "status": "ok" if game else "no_game"})

@app.route('/get_fakemon/<name>')
def get_fakemon(name):
    images_folder = get_images_folder()
    if not images_folder:
        return "No hay juego seleccionado", 404
    
    # Verificar extensión
    if not name.lower().endswith('.png'):
        name += '.png'
    
    image_path = os.path.join(images_folder, name)
    if os.path.exists(image_path):
        return send_file(image_path, mimetype='image/png')
    return f"¡Fakemon no encontrado! {image_path}", 404

@app.route('/games')
def list_games():
    """Lista todos los juegos disponibles"""
    games = listar_juegos()
    return jsonify({"games": games})

@app.route('/panel')
def panel():
    images_folder = get_images_folder()
    if not images_folder:
        return """
        <html>
        <body style="padding: 20px; font-family: Arial;">
            <h2>⚠️ No hay juego seleccionado</h2>
            <p>Por favor, selecciona un juego en el Editor de Equipo primero.</p>
            <p>Si ya lo has hecho, verifica que el archivo <code>juego_actual.txt</code> exista en la carpeta principal.</p>
        </body>
        </html>
        """, 400
    
    fakemon_list = [f for f in os.listdir(images_folder) if f.lower().endswith('.png')]
    return render_template('panel.html', fakemon_list=fakemon_list)

@app.route('/upload', methods=['POST'])
def upload():
    images_folder = get_images_folder()
    if not images_folder:
        return "No hay juego seleccionado", 400
    
    if 'file' not in request.files:
        return redirect(url_for('panel'))
    
    file = request.files['file']
    if file.filename == '':
        return redirect(url_for('panel'))
    
    if file and file.filename.lower().endswith('.png'):
        filename = file.filename
        save_path = os.path.join(images_folder, filename)
        
        # Verificar si ya existe
        if os.path.exists(save_path):
            return f"¡El archivo {filename} ya existe!", 400
        
        file.save(save_path)
        return redirect(url_for('panel'))
    else:
        return "Solo se permiten archivos PNG", 400

if __name__ == '__main__':
    app.run(host='localhost', port=5000, debug=True)