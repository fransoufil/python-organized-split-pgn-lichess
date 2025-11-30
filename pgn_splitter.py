import os
import re
import datetime
import chess.pgn  # pip install python-chess

OPENING_CODES = {
    ("b3", "a6"): "fbd a6",
    ("b3", "a5"): "fbd a5",
    ("b3", "b6"): "fbd b6",
    ("b3", "b5"): "fbd b5",
    ("b3", "c5"): "fbd c5",
    ("b3", "c6"): "fbd c6",
    ("b3", "d5"): "fbd d5",
    ("b3", "d6"): "fbd d6",
    ("b3", "e5"): "fbd e5",
    ("b3", "e6"): "fbd e6",
    ("b3", "f5"): "fbd f5",
    ("b3", "f6"): "fbd f6",
    ("b3", "g5"): "fbd g5",
    ("b3", "g6"): "fbd g6",
    ("b3", "h5"): "fbd h5",
    ("b3", "h6"): "fbd h6",
    ("b3", "Nf6"): "fbd Nf6",
    ("b3", "Nh6"): "fbd Nh6",
    ("b3", "Nc6"): "fbd Nc6",
    ("b3", "Na6"): "fbd Na6",
    ("e3", "a6"): "vk a6",
    ("e3", "a5"): "vk a5",
    ("e3", "b6"): "vk b6",
    ("e3", "b5"): "vk b5",
    ("e3", "c5"): "vk c5",
    ("e3", "c6"): "vk c6",
    ("e3", "d5"): "vk d5",
    ("e3", "d6"): "vk d6",
    ("e3", "e5"): "vk e5",
    ("e3", "e6"): "vk e6",
    ("e3", "f5"): "vk f5",
    ("e3", "f6"): "vk f6",
    ("e3", "g5"): "vk g5",
    ("e3", "g6"): "vk g6",
    ("e3", "h5"): "vk h5",
    ("e3", "h6"): "vk h6",
    ("e3", "Nf6"): "vk Nf6",
    ("e3", "Nh6"): "vk Nh6",
    ("e3", "Nc6"): "vk Nc6",
    ("e3", "Na6"): "vk Na6",
    ("g3", "a6"): "fbr a6",
    ("g3", "a5"): "fbr a5",
    ("g3", "b6"): "fbr b6",
    ("g3", "b5"): "fbr b5",
    ("g3", "c5"): "fbr c5",
    ("g3", "c6"): "fbr c6",
    ("g3", "d5"): "fbr d5",
    ("g3", "d6"): "fbr d6",
    ("g3", "e5"): "fbr e5",
    ("g3", "e6"): "fbr e6",
    ("g3", "f5"): "fbr f5",
    ("g3", "f6"): "fbr f6",
    ("g3", "g5"): "fbr g5",
    ("g3", "g6"): "fbr g6",
    ("g3", "h5"): "fbr h5",
    ("g3", "h6"): "fbr h6",
    ("g3", "Nf6"): "fbr Nf6",
    ("g3", "Nh6"): "fbr Nh6",
    ("g3", "Nc6"): "fbr Nc6",
    ("g3", "Na6"): "fbr Na6",
    ("Nf3", "a6"): "cr a6",
    ("Nf3", "a5"): "cr a5",
    ("Nf3", "b6"): "cr b6",
    ("Nf3", "b5"): "cr b5",
    ("Nf3", "c5"): "cr c5",
    ("Nf3", "c6"): "cr c6",
    ("Nf3", "d5"): "cr d5",
    ("Nf3", "d6"): "cr d6",
    ("Nf3", "e5"): "cr e5",
    ("Nf3", "e6"): "cr e6",
    ("Nf3", "f5"): "cr f5",
    ("Nf3", "f6"): "cr f6",
    ("Nf3", "g5"): "cr g5",
    ("Nf3", "g6"): "cr g6",
    ("Nf3", "h5"): "cr h5",
    ("Nf3", "h6"): "cr h6",
    ("Nf3", "Nf6"): "cr",
    ("Nf3", "Nh6"): "cr Nh6",
    ("Nf3", "Nc6"): "cr Nc6",
    ("Nf3", "Na6"): "cr Na6",
    ("d4", "a6"): "pd a6",
    ("d4", "a5"): "pd a5",
    ("d4", "b6"): "pd b6",
    ("d4", "b5"): "pd b5",
    ("d4", "c5"): "oben",
    ("d4", "c6"): "pd c6",
    ("d4", "d5"): "pd d5",
    ("d4", "d6"): "pd d6",
    ("d4", "e5"): "eng",
    ("d4", "e6"): "hor",
    ("d4", "f5"): "hol",
    ("d4", "f6"): "pd f6",
    ("d4", "g5"): "pd g5",
    ("d4", "g6"): "pd g6",
    ("d4", "h5"): "pd h5",
    ("d4", "h6"): "pd h6",
    ("d4", "Nf6"): "ind",
    ("d4", "Nh6"): "pd Nh6",
    ("d4", "Nc6"): "pd Nc6",
    ("d4", "Na6"): "pd Na6",
    ("c4", "a6"): "ing a6",
    ("c4", "a5"): "ing a5",
    ("c4", "b6"): "ing b6",
    ("c4", "b5"): "ing b5",
    ("c4", "c5"): "ing c5",
    ("c4", "c6"): "ing c6",
    ("c4", "d5"): "ing d5",
    ("c4", "d6"): "ing d6",
    ("c4", "e5"): "ing e5",
    ("c4", "e6"): "ing e6",
    ("c4", "f5"): "ing f5",
    ("c4", "f6"): "ing f6",
    ("c4", "g5"): "ing g5",
    ("c4", "g6"): "ing g6",
    ("c4", "h5"): "ing h5",
    ("c4", "h6"): "ing h6",
    ("c4", "Nf6"): "ing Nf6",
    ("c4", "Nh6"): "ing Nh6",
    ("c4", "Nc6"): "ing Nc6",
    ("c4", "Na6"): "ing Na6",
    ("f4", "a6"): "bir a6",
    ("f4", "a5"): "bir a5",
    ("f4", "b6"): "bir b6",
    ("f4", "b5"): "bir b5",
    ("f4", "c5"): "bir c5",
    ("f4", "c6"): "bir c6",
    ("f4", "d5"): "bir",
    ("f4", "d6"): "bir d6",
    ("f4", "e5"): "bir e5",
    ("f4", "e6"): "bir e6",
    ("f4", "f5"): "bir f5",
    ("f4", "f6"): "bir f6",
    ("f4", "g5"): "bir g5",
    ("f4", "g6"): "bir g6",
    ("f4", "h5"): "bir h5",
    ("f4", "h6"): "bir h6",
    ("f4", "Nf6"): "bir Nf6",
    ("f4", "Nh6"): "bir Nh6",
    ("f4", "Nc6"): "bir Nc6",
    ("f4", "Na6"): "bir Na6",
    ("e4", "a6"): "1. e4 a6",
    ("e4", "a5"): "1. e4 a5",
    ("e4", "b6"): "dfbd",
    ("e4", "b5"): "1. e4 b5",
    ("e4", "c5"): "sic",
    ("e4", "c6"): "ck",
    ("e4", "d5"): "cjc",
    ("e4", "d6"): "pir",
    ("e4", "e5"): "apr",
    ("e4", "e6"): "fra",
    ("e4", "f5"): "1. e4 f5",
    ("e4", "f6"): "1. e4 f6",
    ("e4", "g5"): "1. e4 g5",
    ("e4", "g6"): "dfbr",
    ("e4", "h5"): "1. e4 h5",
    ("e4", "h6"): "1. e4 h6",
    ("e4", "Nf6"): "ale",
    ("e4", "Nh6"): "1. e4 Nh6",
    ("e4", "Nc6"): "nim",
    ("e4", "Na6"): "1. e4 Na6",
}


def sanitize_filename(s: str, max_len: int = 150) -> str:
    s = s.replace("\n", " ").replace("\r", " ")
    s = re.sub(r'[\\/:*?"<>|]', "_", s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[:max_len].rstrip()
    return s


def unique_path(path: str) -> str:
    if not os.path.exists(path):
        return path

    root, ext = os.path.splitext(path)
    counter = 1
    while True:
        new_path = f"{root}_{counter}{ext}"
        if not os.path.exists(new_path):
            return new_path
        counter += 1


def get_prefix_for_game(game, player: str, abbrev: str):
    headers = game.headers
    white = headers.get("White", "")
    black = headers.get("Black", "")
    result = headers.get("Result", "")

    if white == player:
        side_code = "ab"
        outcome = {"1-0": "v", "0-1": "d", "1/2-1/2": "e"}.get(result)
    elif black == player:
        side_code = "a"
        outcome = {"0-1": "v", "1-0": "d", "1/2-1/2": "e"}.get(result)
    else:
        return None

    if outcome is None:
        return None

    return f"{abbrev} {side_code}{outcome}"


def extract_first_move(game):
    board = game.board()
    san_moves = []

    for move in game.mainline_moves():
        san = board.san(move)
        board.push(move)
        san_moves.append(san)
        if len(san_moves) >= 2:
            break

    if len(san_moves) == 0:
        return None, None
    if len(san_moves) == 1:
        return san_moves[0], None

    return san_moves[0], san_moves[1]


def get_opening_code(game):
    white1, black1 = extract_first_move(game)

    if white1 is None:
        return None

    base_white = white1.replace("+", "").replace("#", "")
    base_black = None
    if black1:
        base_black = black1.replace("+", "").replace("#", "")

    for (w, b), code in OPENING_CODES.items():
        if base_white == w and base_black == b:
            return code

    return None


def first_n_full_moves_string(game, n_full_moves: int = 6) -> str:
    board = game.board()
    san_moves = []

    for move in game.mainline_moves():
        san_moves.append(board.san(move))
        board.push(move)

    parts = []
    move_no = 1
    i = 0

    while move_no <= n_full_moves and i < len(san_moves):
        white_move = san_moves[i]
        segment = f"{move_no}. {white_move}"
        i += 1
        if i < len(san_moves):
            segment += f" {san_moves[i]}"
            i += 1
        parts.append(segment)
        move_no += 1

    return " ".join(parts)


def get_fullmove_count_and_last_san(game):
    board = game.board()
    last_fullmove = 0
    last_san = None

    for move in game.mainline_moves():
        last_fullmove = board.fullmove_number
        last_san = board.san(move)
        board.push(move)

    return last_fullmove, last_san


def get_termination_suffix(game) -> str:
    headers = game.headers
    term = headers.get("Termination", "").strip()
    fullmoves, last_san = get_fullmove_count_and_last_san(game)

    if fullmoves == 0:
        return ""

    if term == "Time forfeit":
        return f"t{fullmoves}"

    if term == "Normal":
        if last_san and last_san.endswith("#"):
            return f"m{fullmoves}"
        else:
            return f"a{fullmoves}"

    if term:
        return f"{term.lower()}{fullmoves}"

    return f"t{fullmoves}"


def get_date_info(game):
    headers = game.headers
    for key in ("UTCDate", "Date"):
        val = headers.get(key, "")
        m = re.match(r"(\d{4})[.\-/](\d{2})[.\-/](\d{2})", val)
        if m:
            y, mth, d = m.groups()
            return y, f"{d}{mth}{y[2:]}"
    return "unknown_year", "unknown_date"


def split_pgn_file(input_path: str, output_root: str, player: str, abbrev: str):
    os.makedirs(output_root, exist_ok=True)

    saved = 0
    skipped = 0

    with open(input_path, encoding="utf-8", errors="replace") as f:
        while True:
            game = chess.pgn.read_game(f)
            if game is None:
                break

            prefix = get_prefix_for_game(game, player, abbrev)
            if prefix is None:
                skipped += 1
                continue

            year, date_folder = get_date_info(game)
            date_dir = os.path.join(output_root, year, date_folder)
            os.makedirs(date_dir, exist_ok=True)

            opening_code = get_opening_code(game)
            moves_snippet = first_n_full_moves_string(game)
            termination_suffix = get_termination_suffix(game)

            if opening_code:
                moves_snippet = re.sub(r"^1\.\s+\S+(?:\s+\S+)?", opening_code, moves_snippet)

            base_name_no_ext = sanitize_filename(f"{prefix} {moves_snippet}")
            base_with_term = f"{base_name_no_ext} {termination_suffix}"

            out_path = unique_path(os.path.join(date_dir, base_with_term + ".pgn"))

            with open(out_path, "w", encoding="utf-8") as out_file:
                game.accept(chess.pgn.FileExporter(out_file))

            saved += 1

    return saved, skipped


def run_split(input_path: str, player: str, abbrev: str):
    base_dir = os.path.dirname(input_path)
    date_suffix = datetime.datetime.now().strftime("%d%m%Y")
    output_root = os.path.join(base_dir, f"split_pgn_{player}_{date_suffix}")

    saved, skipped = split_pgn_file(input_path, output_root, player, abbrev)
    return saved, skipped, output_root
