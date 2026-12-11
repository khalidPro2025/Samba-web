from flask import Flask, send_from_directory, render_template_string, request, redirect, url_for, flash
import os

app = Flask(__name__)
app.secret_key = "supersecreto"
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB máximo

SHARED_FOLDER = "/shared"
ALLOWED_EXTENSIONS = {"pdf", "zip", "txt", "rar", "docx"}  # Extensiones permitidas

# Crear la carpeta si no existe
os.makedirs(SHARED_FOLDER, exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET"])
def index():
    files = os.listdir(SHARED_FOLDER)
    html = """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <title>Fichiers Partagés</title>
        <style>
            body { font-family: Arial, sans-serif; background-color: #f9f9f9; margin: 0; padding: 20px; }
            h1 { color: #333; }
            ul { list-style-type: none; padding: 0; }
            li { background: #fff; margin: 10px 0; padding: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            a { text-decoration: none; color: #007BFF; margin-right: 10px; }
            a:hover { text-decoration: underline; }
            .download { font-weight: bold; }
            form { margin-top: 30px; padding: 20px; background: #fff; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            input[type=file] { margin-bottom: 10px; }
            input[type=submit] { background: #007BFF; color: #fff; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
            input[type=submit]:hover { background: #0056b3; }
            .msg { color: green; font-weight: bold; }
            .error { color: red; font-weight: bold; }
        </style>
    </head>
    <body>
        <h1>📂 Fichiers disponibles</h1>
        <ul>
        {% for file in files %}
          <li>
            <span>{{ file }}</span>
            <a href="/download/{{ file }}" target="_blank">Voir</a>
            <a class="download" href="/download/{{ file }}" download>Télécharger</a>
          </li>
        {% endfor %}
        </ul>

        <h2>📤 Envoyer un nouveau fichier</h2>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file" required>
            <br>
            <input type="submit" value="Envoyer">
        </form>

        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, message in messages %}
                <p class="{{ category }}">{{ message }}</p>
            {% endfor %}
          {% endif %}
        {% endwith %}
    </body>
    </html>
    """
    return render_template_string(html, files=files)


@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        flash("❌ Aucun fichier sélectionné", "error")
        return redirect(url_for("index"))

    file = request.files["file"]

    if file.filename == "":
        flash("❌ Nom de fichier vide", "error")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash(f"❌ Type de fichier non autorisé. Seulement : {', '.join(ALLOWED_EXTENSIONS)}", "error")
        return redirect(url_for("index"))

    # Enregistrer le fichier dans le dossier partagé
    save_path = os.path.join(SHARED_FOLDER, file.filename)
    file.save(save_path)
    flash(f"✅ Fichier '{file.filename}' envoyé avec succès.", "msg")
    return redirect(url_for("index"))


@app.route("/download/<path:filename>")
def download(filename):
    return send_from_directory(SHARED_FOLDER, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5010)), debug=False)
