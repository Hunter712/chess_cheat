# Chess Cheat (Stockfish Board Advisor)

A lightweight Python script that reads the current chessboard state from a live Google Chrome tab, converts it to FEN, and queries a local [Stockfish](https://stockfishchess.org/) UCI engine to print the best move in real time.

## How It Works

1. Connects to an existing Google Chrome instance via Chrome DevTools remote debugging (`127.0.0.1:9222`).
2. Scrapes the active page HTML with `BeautifulSoup` to extract:
   - Piece positions from `.piece` elements (`square-XY` and piece color/type classes)
   - Active turn from `.clock-player-turn` (`clock-white` / `clock-black`)
3. Builds a FEN string and passes it to Stockfish via `python-chess` (`depth=20`).
4. Polls the board every `0.3` seconds and prints `Stockfish advice: <move>` whenever it is your turn.

## Project Structure

- `main.py` — Main script for Chrome connection, HTML-to-FEN parsing, and Stockfish evaluation.
- `stockfish-macos-m1-apple-silicon` — Pre-included Stockfish binary for macOS (Apple Silicon).

## Requirements

- **Python 3.12+**
- **Google Chrome**
- **Stockfish** binary (included for macOS Apple Silicon; replace `STOCKFISH_PATH` in `main.py` for other platforms)
- Python packages:
  - `selenium`
  - `beautifulsoup4`
  - `chess` (`python-chess`)

## Setup

1. Create and activate a virtual environment (or use the existing `.venv`):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install selenium beautifulsoup4 python-chess
   ```

3. Ensure the Stockfish binary is executable (macOS/Linux):
   ```bash
   chmod +x ./stockfish-macos-m1-apple-silicon
   ```

## Usage

1. **Start Google Chrome with remote debugging enabled** (macOS):
   ```bash
   /Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
     --remote-debugging-port=9222 \
     --user-data-dir="/tmp/chromeprofile"
   ```

2. **Open your chess game** in that Chrome window.

3. **Run the script**:
   ```bash
   python main.py
   ```

4. **Enter your color** when prompted (`w` for White, `b` for Black):
   ```text
   Type your color: w
   ```

5. Watch the terminal for move suggestions (`Stockfish advice: e2e4`). Press `Ctrl+C` to stop.

## Configuration

You can adjust the engine settings in `main.py`:

- **Engine binary path:** Update `STOCKFISH_PATH` if you are on Windows, Linux, or Intel macOS.
- **Search depth:** Change `chess.engine.Limit(depth=20)` in `main()`.
- **Strength limit:** Uncomment `engine.configure({"UCI_LimitStrength": True, "UCI_Elo": 1500})` in `main()` to cap the engine's playing strength.

## Limitations

- **DOM selectors:** `get_fen_from_html()` relies on `.piece`, `square-XX`, and `.clock-player-turn` classes (typical of Chess.com's web board). Other sites may require updating the parser.
- **FEN metadata:** Castling rights (`KQkq`), en passant (`-`), and move counters (`0 1`) are static in the generated FEN string.
