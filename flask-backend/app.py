from flask import Flask, send_from_directory, render_template_string, request, redirect, url_for, flash, abort
from werkzeug.utils import secure_filename
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "changez-moi")
app.config["MAX_CONTENT_LENGTH"] = int(os.environ.get("MAX_UPLOAD_MB", 1024)) * 1024 * 1024  # 1 Go par défaut

SHARED_FOLDER = os.environ.get("SHARED_FOLDER", "/shared")
ALLOWED_EXTENSIONS = {
    "pdf", "zip", "txt", "rar", "docx", "doc", "xlsx", "xls", "pptx", "ppt", "csv",
    "png", "jpg", "jpeg", "gif", "mp3", "mp4", "7z", "odt",
}
CATEGORIES = {
    "Documents": {"pdf", "docx", "doc", "txt", "odt", "xlsx", "xls", "pptx", "ppt", "csv"},
    "Images": {"png", "jpg", "jpeg", "gif"},
    "Médias": {"mp3", "mp4"},
    "Archives": {"zip", "rar", "7z"},
}

os.makedirs(SHARED_FOLDER, exist_ok=True)


def ext_of(name):
    return name.rsplit(".", 1)[1].lower() if "." in name else ""


def allowed_file(filename):
    return ext_of(filename) in ALLOWED_EXTENSIONS


def category_of(name):
    e = ext_of(name)
    for cat, exts in CATEGORIES.items():
        if e in exts:
            return cat
    return "Autres"


def human_size(n):
    for unit in ("o", "Ko", "Mo", "Go"):
        if n < 1024 or unit == "Go":
            return f"{n:.0f} {unit}" if unit == "o" else f"{n:.1f} {unit}"
        n /= 1024


def list_files():
    items = []
    for entry in os.scandir(SHARED_FOLDER):
        if not entry.is_file():
            continue
        st = entry.stat()
        items.append({
            "name": entry.name,
            "size": st.st_size,
            "size_h": human_size(st.st_size),
            "date": datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M"),
            "mtime": st.st_mtime,
            "cat": category_of(entry.name),
        })
    return items


PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fichiers partagés</title>
<style>
  body { font-family: Arial, sans-serif; background:#f4f6f9; margin:0; padding:20px; color:#222; }
  .wrap { max-width: 960px; margin: auto; }
  h1 { margin-top:0; }
  .card { background:#fff; border-radius:8px; box-shadow:0 2px 4px rgba(0,0,0,.1); padding:16px 20px; margin-bottom:20px; }
  .stats { color:#555; font-size:14px; }
  .bar { display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
  input[type=text], select { padding:8px; border:1px solid #ccc; border-radius:5px; }
  input[type=text] { flex:1; min-width:180px; }
  button, .btn { background:#007BFF; color:#fff; border:none; padding:8px 14px; border-radius:5px; cursor:pointer; text-decoration:none; font-size:14px; }
  button:hover, .btn:hover { background:#0056b3; }
  .danger { background:#d9534f; } .danger:hover { background:#b52b27; }
  .secondary { background:#6c757d; }
  h2.cat { font-size:16px; border-bottom:2px solid #007BFF; padding-bottom:4px; margin:20px 0 8px; }
  table { width:100%; border-collapse:collapse; }
  td, th { padding:8px; border-bottom:1px solid #eee; text-align:left; font-size:14px; }
  td.actions { white-space:nowrap; text-align:right; }
  td.actions form { display:inline; }
  .msg { color:green; font-weight:bold; } .error { color:#c00; font-weight:bold; }
  .empty { color:#777; }
</style>
</head>
<body><div class="wrap">
<h1>📂 Fichiers partagés</h1>

{% with messages = get_flashed_messages(with_categories=true) %}
  {% for category, message in messages %}<p class="{{ category }}">{{ message }}</p>{% endfor %}
{% endwith %}

<div class="card">
  <h3 style="margin-top:0">📤 Envoyer des fichiers</h3>
  <form action="/upload" method="post" enctype="multipart/form-data" class="bar">
    <input type="file" name="files" multiple required>
    <button type="submit">Envoyer</button>
  </form>
  <p class="stats">Taille max : {{ max_mb }} Mo par envoi. Types autorisés : {{ exts }}.</p>
</div>

<div class="card">
  <form method="get" class="bar">
    <input type="text" name="q" value="{{ q }}" placeholder="Rechercher un fichier…">
    <select name="sort">
      <option value="name" {{ 'selected' if sort=='name' }}>Nom</option>
      <option value="date" {{ 'selected' if sort=='date' }}>Plus récents</option>
      <option value="size" {{ 'selected' if sort=='size' }}>Plus gros</option>
    </select>
    <button type="submit">Filtrer</button>
    {% if q or sort != 'name' %}<a class="btn secondary" href="/">Réinitialiser</a>{% endif %}
  </form>
  <p class="stats">{{ total }} fichier(s) · {{ total_size }} utilisés</p>

  {% if not groups %}<p class="empty">Aucun fichier.</p>{% endif %}
  {% for cat, files in groups %}
    <h2 class="cat">{{ cat }} ({{ files|length }})</h2>
    <table>
      {% for f in files %}
      <tr>
        <td>{{ f.name }}</td>
        <td>{{ f.size_h }}</td>
        <td>{{ f.date }}</td>
        <td class="actions">
          <a class="btn secondary" href="{{ url_for('view', filename=f.name) }}" target="_blank">Voir</a>
          <a class="btn" href="{{ url_for('download', filename=f.name) }}">Télécharger</a>
          <form action="{{ url_for('delete', filename=f.name) }}" method="post"
                onsubmit="return confirm('Supprimer définitivement « {{ f.name|replace("'", "\\'") }} » ?');">
            <button class="danger" type="submit">Supprimer</button>
          </form>
        </td>
      </tr>
      {% endfor %}
    </table>
  {% endfor %}
</div>
</div></body></html>
"""


@app.route("/")
def index():
    q = request.args.get("q", "").strip().lower()
    sort = request.args.get("sort", "name")
    files = list_files()
    total_size = human_size(sum(f["size"] for f in files))
    if q:
        files = [f for f in files if q in f["name"].lower()]
    keys = {
        "name": lambda f: f["name"].lower(),
        "date": lambda f: -f["mtime"],
        "size": lambda f: -f["size"],
    }
    files.sort(key=keys.get(sort, keys["name"]))
    order = list(CATEGORIES) + ["Autres"]
    groups = [(c, [f for f in files if f["cat"] == c]) for c in order]
    groups = [(c, fs) for c, fs in groups if fs]
    return render_template_string(
        PAGE, groups=groups, q=q, sort=sort, total=len(files), total_size=total_size,
        max_mb=app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024),
        exts=", ".join(sorted(ALLOWED_EXTENSIONS)),
    )


@app.route("/upload", methods=["POST"])
def upload_file():
    files = [f for f in request.files.getlist("files") if f.filename]
    if not files:
        flash("❌ Aucun fichier sélectionné", "error")
        return redirect(url_for("index"))
    for file in files:
        name = secure_filename(file.filename)
        if not name or not allowed_file(name):
            flash(f"❌ Type de fichier non autorisé : {file.filename}", "error")
            continue
        file.save(os.path.join(SHARED_FOLDER, name))
        flash(f"✅ Fichier '{name}' envoyé avec succès.", "msg")
    return redirect(url_for("index"))


@app.route("/download/<path:filename>")
def download(filename):
    return send_from_directory(SHARED_FOLDER, filename, as_attachment=True)


@app.route("/view/<path:filename>")
def view(filename):
    return send_from_directory(SHARED_FOLDER, filename, as_attachment=False)


@app.route("/delete/<path:filename>", methods=["POST"])
def delete(filename):
    path = os.path.realpath(os.path.join(SHARED_FOLDER, filename))
    if os.path.dirname(path) != os.path.realpath(SHARED_FOLDER) or not os.path.isfile(path):
        abort(404)
    os.remove(path)
    flash(f"🗑️ Fichier '{filename}' supprimé.", "msg")
    return redirect(url_for("index"))


@app.errorhandler(413)
def too_large(_):
    flash("❌ Fichier trop volumineux.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5010)), debug=False)
