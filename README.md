# Turbo Polaroid 🚀📸

Turbo Polaroid is an ultra-fast, zero-interface desktop automation tool built in Python (powered by `uv` and `Pillow`). It allows photography businesses and print shops to instantly assemble individual photos into standard **10x15.2 cm (4x6") print-ready sheets** with a perfect, classic Polaroid layout—all with a single drag-and-drop action.

---

## Features ✨

- **Drag & Drop Simplicity:** No complex web forms, local ports, or desktop windows. Just drag any customer folder and drop it onto the executable.
- **Perfect 300 DPI Quality:** Generates high-definition layouts calibrated exactly to **7.2 x 8.6 cm** for the Polaroid frame and **6.2 x 6.2 cm** for the square photo.
- **Smart File Organization:** Automates your workflow by creating an `Ñ/` subfolder inside the target directory, moving all original photos there, and leaving only the print-ready pairs in the root folder.


---
## Production Workflow 🎯
Once you have the Turbo Polaroid.exe file, you can move it to your Desktop or any preferred directory.

1. Get your customer's folder containing the raw images (e.g., Photos_John).

2. Drag the entire folder and drop it directly onto the Turbo Polaroid.exe icon.

3. The program will execute instantly in the background.

---
### Developer Workflow

**Setup**
```bash
uv sync
.venv\Scripts\activate
```
**Test**
```bash
uv run src/main.py path/to/folder
```

**Build**
```bash
uv run task build
```
---
## Before & After Result:

### Before dropping:
```Plaintext
📁 Photos_John/
├── photoA.jpg
├── photoB.png
├── photoC.jpeg
└── photoD.webp
```

### After dropping (Instantly organized):
```Plaintext
📁 Photos_John/
├── 📁 Ñ/                  <-- Original files automatically moved here
│   ├── photoA.jpg
│   ├── photoB.png
│   ├── photoC.jpeg
│   └── photoD.webp
├── 🖼️ Pol 1.jpg          <-- Print-ready 10x15cm layout (photoA + photoB)
└── 🖼️ Pol 2.jpg          <-- Print-ready 10x15cm layout (photoC + photoD)
```

### Now, simply open the folder and send the Pol_*.jpg files straight to your printer software!
