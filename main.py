from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import chess
import chess.engine
import time

# path to Stockfish model
STOCKFISH_PATH = "./stockfish-macos-m1-apple-silicon"


def connect_to_chrome():
    # command for opening chrome /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir="/tmp/chromeprofile"
    # connecting to opened chrome
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    return driver


def get_fen_from_html(driver):
    # get HTML page
    html = driver.page_source
    soup = BeautifulSoup(html, 'html.parser')

    # create empty board
    board = [[" " for _ in range(8)] for _ in range(8)]
    turn = ""

    # find all pieces in class piece...
    data = soup.find_all(class_='piece')

    for element in data:

        current_piece_index = ""
        current_piece_name = ""

        for piece_data in element.get('class'):
            if piece_data.startswith("square-"):
                current_piece_index = piece_data.split("-")[1]
            elif len(piece_data) == 2:
                if piece_data.startswith("b"):
                    current_piece_name = piece_data[1:]
                elif piece_data.startswith("w"):
                    current_piece_name = piece_data[1:].upper()

        if current_piece_index and current_piece_name:
            board[int(current_piece_index[1]) - 1][int(current_piece_index[0]) - 1] = current_piece_name

    # check color of pieces to understand how to rotate board, for FEN black pieces always at the top
    board = board[::-1]
    if board[0][0].isupper():
        for row in board:
            row.reverse()

    # for element in board:
    #     print(element)

    fen_string = ""
    for line in board:
        counter = 0
        for element in line:
            if element == " ":
                counter += 1
            else:
                if counter > 0:
                    fen_string += str(counter)
                    counter = 0
                fen_string += element

        if counter > 0:
            fen_string += str(counter)

        fen_string += "/"

    fen_string = fen_string.rstrip('/')

    # find active clock
    active_clock = soup.find(class_='clock-player-turn')

    if active_clock:
        # check classes for active clock
        clock_classes = active_clock.get('class', [])

        if 'clock-white' in clock_classes:
            turn = 'w'  # white turn
        elif 'clock-black' in clock_classes:
            turn = 'b'  # black turn

    return f"{fen_string} {turn} KQkq - 0 1"


def main():
    try:
        driver = connect_to_chrome()
    except Exception as e:
        print(f"Can't connect to Chrome: {e}")

    try:
        engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
        #engine.configure({"UCI_LimitStrength": True, "UCI_Elo": 1500})
    except Exception as e:
        print(f"Can't open Stockfish: {e}")


    last_fen = ""
    my_color = ""

    while my_color not in ['w', 'b']:
        my_color = input("Type your color: ").strip().lower()

    board = chess.Board()

    try:
        while True:
            fen = get_fen_from_html(driver)

            if not fen:
                continue

            if fen != last_fen:
                last_fen = fen

                current_turn = fen.split(" ")[1]

                if current_turn == my_color:
                    try:

                        board.set_fen(fen)
                        result = engine.play(board, chess.engine.Limit(depth=20))

                        #print(f"FEN: {fen}")
                        print(f"Stockfish advice: {result.move}")
                    except Exception as e:
                        print(e)
                else:
                    print("Waiting...")

            time.sleep(0.3)

    except KeyboardInterrupt:
        pass
    finally:
        engine.quit()


if __name__ == "__main__":
    main()