import os
import subprocess
import sys
from flask import Flask, render_template, request, redirect, url_for, abort
from werkzeug.utils import secure_filename

from pgn_splitter import run_split
from organizar_pgn import process_directory

# pip install flask python-chess chardet

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SPLIT_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads_split")
ORG_UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads_organizar")
ORG_DEST_FOLDER = os.path.join(BASE_DIR, "organized_pgn")

for folder in (SPLIT_UPLOAD_FOLDER, ORG_UPLOAD_FOLDER, ORG_DEST_FOLDER):
    os.makedirs(folder, exist_ok=True)

app.config["SPLIT_UPLOAD_FOLDER"] = SPLIT_UPLOAD_FOLDER
app.config["ORG_UPLOAD_FOLDER"] = ORG_UPLOAD_FOLDER


@app.route("/")
def home():
    return render_template(
        "home.html",
        split_upload_folder=SPLIT_UPLOAD_FOLDER,
        org_upload_folder=ORG_UPLOAD_FOLDER,
    )


@app.route("/split", methods=["GET", "POST"])
def split_pgn():
    if request.method == "POST":
        player = (request.form.get("player") or "").strip()
        abbrev = (request.form.get("abbrev") or "").strip()
        file = request.files.get("pgn_file")

        errors = []
        if not player:
            errors.append("Informe o nome exato do jogador (como aparece no PGN).")
        if not abbrev:
            errors.append("Informe a abreviação desejada.")
        if not file or file.filename == "":
            errors.append("Selecione um arquivo PGN.")

        form = {"player": player, "abbrev": abbrev}

        if errors:
            return render_template("split.html", errors=errors, form=form)

        filename = secure_filename(file.filename)
        input_path = os.path.join(SPLIT_UPLOAD_FOLDER, filename)
        file.save(input_path)

        saved, skipped, output_root = run_split(input_path, player, abbrev)

        return render_template(
            "split_result.html",
            player=player,
            abbrev=abbrev,
            saved=saved,
            skipped=skipped,
            output_root=output_root,
        )

    return render_template("split.html", errors=[], form={"player": "", "abbrev": ""})


@app.route("/organizar", methods=["GET", "POST"])
def organizar_pgn_view():
    if request.method == "POST":
        successes, failures, dest_root = process_directory(
            ORG_UPLOAD_FOLDER, ORG_DEST_FOLDER, move=False
        )

        return render_template(
            "organizar_result.html",
            successes=successes,
            failures=failures,
            dest_root=dest_root,
        )

    pgn_files = [
        f for f in os.listdir(ORG_UPLOAD_FOLDER)
        if f.lower().endswith(".pgn")
    ]
    total_files = len(pgn_files)

    return render_template("organizar.html", total_files=total_files)



@app.route("/open_dir")
def open_dir():
    path = request.args.get("path")
    if not path:
        abort(400, description="Caminho não informado.")
    if not os.path.isdir(path):
        abort(404, description="Diretório não encontrado.")

    try:
        if os.name == "nt":  # Windows
            os.startfile(path)
        elif sys.platform == "darwin":  # macOS
            subprocess.Popen(["open", path])
        else:  # Linux / outros
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        print(f"[ERRO] Ao tentar abrir diretório: {e}")

    return redirect(request.referrer or url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
