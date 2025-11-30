import os
import chess.pgn
import re
import datetime
import shutil
import chardet

# Mapeamento de números de mês para nomes (em português)
month_names = {
    '1': 'janeiro', '01': 'janeiro',
    '2': 'fevereiro', '02': 'fevereiro',
    '3': 'março', '03': 'março',
    '4': 'abril', '04': 'abril',
    '5': 'maio', '05': 'maio',
    '6': 'junho', '06': 'junho',
    '7': 'julho', '07': 'julho',
    '8': 'agosto', '08': 'agosto',
    '9': 'setembro', '09': 'setembro',
    '10': 'outubro',
    '11': 'novembro',
    '12': 'dezembro'
}


def process_file(full_path: str, dest_root: str, move: bool = False) -> bool:
    # Processa um único arquivo PGN.
    # - Lê a data do header 'Date' (se existir) ou data de modificação do arquivo.
    # - Cria a pasta: dest_root / ano / MM_nomeMes / DDMMAA
    # - Copia (padrão) ou move o arquivo para essa pasta.
    # Retorna True em caso de sucesso, False em caso de erro.
    try:
        # Detectar codificação
        with open(full_path, "rb") as pgn_file:
            raw_data = pgn_file.read()
            encoding = chardet.detect(raw_data)["encoding"] or "utf-8"

        # Ler só o primeiro jogo para pegar o cabeçalho
        with open(full_path, encoding=encoding, errors="replace") as pgn_file:
            game = chess.pgn.read_game(pgn_file)

        if game is None:
            print(f"[WARN] Não foi possível ler jogo em: {full_path}")
            return False

        # Data do cabeçalho ou data de modificação
        raw_date = game.headers.get("Date", "") or ""
        if raw_date and "?" not in raw_date:
            date_str = raw_date
        else:
            mtime = os.path.getmtime(full_path)
            date_str = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")

        # Tenta quebrar a data no formato ano-mês-dia, aceitando ., -, /
        try:
            year, month, day = re.split(r"[./-]", date_str)
        except ValueError:
            now = datetime.datetime.now()
            year = str(now.year)
            month = f"{now.month:02d}"
            day = f"{now.day:02d}"

        # Resolve nome do mês
        month_key = month.zfill(2)
        month_name = month_names.get(month_key)
        if not month_name:
            now = datetime.datetime.now()
            month_key = f"{now.month:02d}"
            month_name = month_names[month_key]

        month_folder = f"{month_key}_{month_name}"
        last_dir = f"{day}{month_key}{year[2:]}"  # ex.: 20/11/2025 -> 201125

        # Pasta final
        new_dir = os.path.join(dest_root, year, month_folder, last_dir)
        os.makedirs(new_dir, exist_ok=True)

        filename = os.path.basename(full_path)
        dest_path = os.path.join(new_dir, filename)

        # Se move=True, remove de uploads; se move=False, só copia
        if move:
            shutil.move(full_path, dest_path)
        else:
            shutil.copy2(full_path, dest_path)

        return True

    except Exception as e:
        print(f"[ERRO] Falha ao processar {full_path}: {e}")
        return False


def process_directory(directory: str, dest_root: str, move: bool = False):
    # Percorre todos os .pgn em 'directory', chama process_file()
    # e retorna (successes, failures, dest_root).
    successes = 0
    failures = 0

    os.makedirs(dest_root, exist_ok=True)

    for root, _, files in os.walk(directory):
        for filename in files:
            if not filename.lower().endswith(".pgn"):
                continue

            full_path = os.path.join(root, filename)
            ok = process_file(full_path, dest_root, move=move)

            if ok:
                successes += 1
            else:
                failures += 1

    return successes, failures, dest_root
