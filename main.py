import chess 
import chess.engine 
import chess.pgn 
import traceback
import random
import os
import subprocess
import sys
from colorama import init, Fore, Style 

# Path to your engine executable (UCI engine)
engine_path = r""
# Path to the source code (for backup/archiving)
source_code_path = r""
# Path to WinRAR executable
winrar_path = r"C:\Program Files\WinRAR\WinRAR.exe"
# Files and folders you want to include (relative to source_path)
items_to_archive = [
    "src",
]

init(autoreset=True)

def archive(match_number):
    destination_path = f"matches/match_" + f"{match_number}"
    rar_name = "backup.rar"
    rar_path = os.path.join(destination_path, rar_name)

    # Make sure destination directory exists
    os.makedirs(destination_path, exist_ok=True)

    # Construct command
    cmd = [winrar_path, "a", "-ep1", rar_path]  # "-ep1" excludes base directory structure
    for item in items_to_archive:
        item_path = os.path.join(source_code_path, item)
        if os.path.exists(item_path):
            cmd.append(item_path)

    # Run command
    subprocess.run(cmd)
def play_match(engine1_path, engine2_path, fen_file="tests/fens.txt",
               num_games=100, time_per_move=0.3, matches_dir="matches"):
    
    os.makedirs(matches_dir, exist_ok=True)
    existing = [d for d in os.listdir(matches_dir) if os.path.isdir(os.path.join(matches_dir, d))]
    match_number = len(existing) + 1
    match_dir = os.path.join(matches_dir, f"match_{match_number}")
    os.makedirs(match_dir, exist_ok=True)
    archive(match_number)
    pgn_file = os.path.join(match_dir, "games.pgn")
    error_file = os.path.join(match_dir, "errors.log")

    games = []
    error_log = open(error_file, "w", encoding="utf-8")

    engine1_name = os.path.splitext(os.path.basename(engine1_path))[0]
    engine2_name = os.path.splitext(os.path.basename(engine2_path))[0]
    print(f"{engine1_name} vs {engine2_name}")
    print(f"Playing {num_games} games, {time_per_move}s per move")

    with open(fen_file, "r", encoding="utf-8") as f:
        fen_list = [line.strip() for line in f if line.strip()]

    score1, score2 = 0.0, 0.0
    mini_matches1, mini_matches2 = 0.0, 0.0
    game_counter = 0
    print(f'Game {game_counter}/{num_games} | '
                f'Mini-matches: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{mini_matches1} – {Fore.GREEN}{mini_matches2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL} | '
                f'Overall score: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{score1} – {Fore.GREEN}{score2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL}   ',
                end='\r', flush=True)
    try:
        engine1 = chess.engine.SimpleEngine.popen_uci(engine1_path)
        engine2 = chess.engine.SimpleEngine.popen_uci(engine2_path)
        positions = random.sample(fen_list, num_games // 2)
        for i in range(num_games // 2):
            fen = positions[i]
            mini_score1, mini_score2 = 0.0, 0.0

            for color_reversal in range(2):
                game_counter += 1

                if color_reversal == 0:
                    white_engine, black_engine = engine1, engine2
                    white_name, black_name = engine1_name, engine2_name
                else:
                    white_engine, black_engine = engine2, engine1
                    white_name, black_name = engine2_name, engine1_name

                board = chess.Board(fen=fen)
                game = chess.pgn.Game()
                game.headers["Event"] = "Engine Match"
                game.headers["Site"] = "Local"
                game.headers["Round"] = str(game_counter)
                game.headers["FEN"] = fen
                game.headers["White"] = white_name
                game.headers["Black"] = black_name
                game.setup(board)

                node = game
                error_occurred = False

                try:
                    while not board.is_game_over():
                        engine_to_move = white_engine if board.turn == chess.WHITE else black_engine
                        try:
                            result = engine_to_move.play(board, chess.engine.Limit(time=time_per_move))
                            board.push(result.move)
                            node = node.add_variation(result.move)
                        except Exception as e:
                            error_msg = (f"Error in game {game_counter}, move {board.fullmove_number}, "
                                         f"side: {'White' if board.turn else 'Black'}\n{str(e)}\n")
                            error_log.write(error_msg)
                            error_log.write(traceback.format_exc() + "\n")
                            error_occurred = True
                            break

                    if error_occurred:
                        if board.turn == chess.WHITE:
                            if white_name == engine1_name:
                                score2 += 1
                                mini_score2 += 1
                            else:
                                score1 += 1
                                mini_score1 += 1
                        else:
                            if white_name == engine1_name:
                                score1 += 1
                                mini_score1 += 1
                            else:
                                score2 += 1
                                mini_score2 += 1
                        game.headers["Result"] = "1-0" if board.turn == chess.BLACK else "0-1"
                    else:
                        result = board.result()
                        game.headers["Result"] = result
                        if result == "1-0":
                            if white_name == engine1_name:
                                score1 += 1
                                mini_score1 += 1
                            else:
                                score2 += 1
                                mini_score2 += 1
                        elif result == "0-1":
                            if black_name == engine1_name:
                                score1 += 1
                                mini_score1 += 1
                            else:
                                score2 += 1
                                mini_score2 += 1
                        elif result == "1/2-1/2":
                            score1 += 0.5
                            score2 += 0.5
                            mini_score1 += 0.5
                            mini_score2 += 0.5

                    games.append(game)

                except Exception as e:
                    error_log.write(f"Unexpected fatal error in game {game_counter}: {str(e)}\n")
                    error_log.write(traceback.format_exc() + "\n")
                    game.headers["Result"] = "1/2-1/2"
                    score1 += 0.5
                    score2 += 0.5
                    mini_score1 += 0.5
                    mini_score2 += 0.5
                    games.append(game)

            if mini_score1 > mini_score2:
                mini_matches1 += 1
            elif mini_score2 > mini_score1:
                mini_matches2 += 1
            else:
                mini_matches2 += 0.5
                mini_matches1 += 0.5


            # Live print with new color scheme
            print(f'Game {game_counter}/{num_games} | '
                f'Mini-matches: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{mini_matches1} – {Fore.GREEN}{mini_matches2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL} | '
                f'Overall score: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{score1} – {Fore.GREEN}{score2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL}   ',
                end='\r', flush=True)

        engine1.quit()
        engine2.quit()

        with open(pgn_file, "w", encoding="utf-8") as pgn_out:
            for g in games:
                print(g, file=pgn_out, end="\n\n")

        # Final results
        print(f'\nFinal Mini-match score: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{mini_matches1} – {Fore.GREEN}{mini_matches2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL}')
        print(f'Final Overall score: {Fore.CYAN}"{engine1_name}" {Fore.GREEN}{score1} – {Fore.GREEN}{score2} {Fore.MAGENTA}"{engine2_name}"{Style.RESET_ALL}')
        print(f"Match saved in {match_dir}")

    finally:
        error_log.close()

def get_num_of_games():
    all_fens = open("tests/fens.epd").readlines()
    num_of_games = 200 if not "num" in sys.argv else min(int(
    sys.argv[sys.argv.index("num") + 1]), len(all_fens))
    return num_of_games

def get_name():
    their_name = ""
    engines = os.listdir("engines")
    if "vs" in sys.argv:
        i = sys.argv.index("vs")
        if f"{sys.argv[i+1]}.exe" in engines:
            their_name = sys.argv[i+1] + ".exe"
    return their_name
    

if __name__ == "__main__":
    their_name = get_name()
    engine2_path = "engines/" + their_name if their_name != "" else engine_path
    time_limit = 0.2 if not "time" in sys.argv else float(
        sys.argv[sys.argv.index("time") + 1])
    play_match(engine_path, engine2_path,
               fen_file="tests/fens.epd",
               num_games=get_num_of_games(),
               time_per_move=time_limit,
               matches_dir="matches")

