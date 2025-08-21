# Chess Engine Test Script

This script allows you to run **engine-vs-engine matches** with flexible settings, track results, and automatically archive source code for each match.

---

## 📦 Installation

### 1. Clone or download the repository

```bash
git clone https://github.com/rezaxgz/chess-engine-test
cd chess-engine-test
```

### 2. Install Python dependencies

Install dependencies via **pip**:

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

Open `main.py` and adjust the following paths at the top:

```python
# Path to your engine executable (UCI engine)
engine_path = r""

# Path to the source code (for backup/archiving)
source_code_path = r""

# Path to WinRAR executable
winrar_path = r"C:\Program Files\WinRAR\WinRAR.exe"
```

### Items archived per match

You can modify which files and folders are included in the archive:

```python
items_to_archive = [
    "src",
    ".gitignore",
]
```
### 🔗 Example engines to test with

You can download free chess engines from:

* [Ruchess (Rust)](https://github.com/rezaxgz/ruchess/releases)
* [Rustic (Rust)](https://github.com/mvanthoor/rustic/releases)
* [Seb Lague's Coding Adventure (C#)](https://github.com/SebLague/Chess-Coding-Adventure/releases)

Place the downloaded `.exe` files inside the `engines/` folder.

---

## ▶️ Usage

Run the script from the command line:

```bash
python main.py
```

### Optional arguments:

* **Set number of games**

  ```bash
  python main.py num 100
  ```

  Runs 100 games (default: 200, limited by FEN list).

* **Set time per move (seconds)**

  ```bash
  python main.py time 0.5
  ```

  Runs games with 0.5 seconds per move.

* **Choose opponent engine**
  Place engines in the `engines/` folder. Then run:

  ```bash
  python main.py vs stockfish
  ```

  (script will look for `engines/stockfish.exe`).

---
## 📂 Match Results

* All matches are stored under `matches/`
* Each match folder contains:

  * `games.pgn` → PGN file with all games
  * `errors.log` → error tracebacks
  * `backup.rar` → archived source code snapshot

Example:

```
matches/
 └── match_1/
      ├── games.pgn
      ├── errors.log
      └── backup.rar
```

---