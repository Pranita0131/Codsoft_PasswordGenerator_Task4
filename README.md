# Password Generator (Tkinter)

A polished, modern desktop password generator built with Python and Tkinter. It follows your brief:

- Generate strong random passwords.
- User chooses desired length and complexity.
- Display the generated password on screen.

Beyond the basics, this app adds UX niceties like a strength meter, copy/save, history, and a cohesive dark theme.

## Features

- **Length control**: Slider and spinbox from 4–64.
- **Character sets**: Lowercase, Uppercase, Digits, Symbols, with an option to avoid ambiguous characters (e.g., O/0, l/1, I, |).
- **One-click generate**: Cryptographically secure randomness (`random.SystemRandom`).
- **Strength meter**: Entropy-based estimate with clear color-coded labels.
- **Show/Hide**: Toggle bullets for privacy while working in shared spaces.
- **Copy & Save**: Copy to clipboard or append to a text file.
- **History**: Keep the last 50 generated passwords; double-click to reuse and auto-copy.
- **Responsive modern UI**: Dark, accessible theme with thoughtful spacing and typography.

## Color Palette

- **Background**: `#0f172a`
- **Surface**: `#111827`
- **Text (primary)**: `#e5e7eb`
- **Muted text**: `#94a3b8`
- **Accent / Primary**: `#22d3ee`
- **Success (strong)**: `#34d399`
- **Warning (fair)**: `#f59e0b`
- **Danger (weak/error)**: `#f87171`

You can tweak these in `app.py` inside the `_build_style` method.

## Requirements

- Python 3.9+ (Tkinter is included with standard Python on Windows/macOS).
- No external packages required.

## How to Run (Windows)

1. Install Python from https://www.python.org/downloads/ (ensure "Add python.exe to PATH" is checked).
2. Open this project folder.
3. Double-click `app.py` OR open a terminal in this folder and run:

   ```bash
   python app.py
   ```

The application window will open.

## Usage

1. Choose the password **Length** using the slider or spinbox.
2. Select **Character sets** and whether to **Avoid ambiguous** characters.
3. Click **Generate**. The password appears in the input field.
4. Use **Show/Hide** to toggle visibility.
5. Click **Copy** to send it to the clipboard.
6. Click **Save…** to append it to a file of your choice.
7. View and reuse previous results from the **History** panel (double-click to copy).

## Security Notes

- Always store generated passwords in a secure password manager.
- The **Save** button appends to a plain-text file—use with care and keep the file protected.
- Entropy shown is an estimate; real-world security depends on how you store and use passwords.

## Project Structure

- `app.py` — main Tkinter application.
- `README.md` — this guide.

## Packaging (Optional)

If you want a single executable for distribution, you can use PyInstaller:

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed app.py
```

The executable will be in the `dist/` folder.
