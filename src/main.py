import os
import sys
import shutil
from PIL import Image, ImageOps
import pillow_avif
from pillow_heif import register_heif_opener

register_heif_opener()

DPI = 300

# Paper dimensions
PAPER_WIDTH = 1795
PAPER_HEIGHT = 1205

# Polaroid dimensions
POLAROID_WIDTH = 894
POLAROID_HEIGHT = 1205

# Internal photo square dimensions
PHOTO_WIDTH = 787
PHOTO_HEIGHT = 895

# Top and side margins for centering the square photo inside the frame
MARGIN_X = 51
MARGIN_Y = 61

# Allowed image file extensions
VALID_EXTENSIONS = (
    '.jpg', '.jpeg', '.jpe',        # JPEG
    '.png',                         # PNG
    '.webp',                        # WebP
    '.bmp', '.dib',                 # Bitmap
    '.tiff', '.tif',                # TIFF
    '.gif',                         # GIF
    '.ico',                         # Ícones
    '.ppm', '.pgm', '.pbm', '.pnm', # Formatos Netpbm
    '.heic', '.heif',               # HEIF/HEIC (com plugin pillow-heif)
    '.avif',                        # AVIF (com plugin pillow-avif)
    '.jp2', '.j2k', '.jpf',         # JPEG 2000
    '.psd',                         # Adobe Photoshop
    '.eps',                         # Encapsulated PostScript
    '.sgi',                         # SGI image format
    '.tga', '.icns',                # TGA e Apple ICNS
    '.msp', '.pcx'
)

def resource_path(relative_path):
    """Returns the absolute path to resources, working both in normal mode and inside the PyInstaller bundle."""
    try:
        # PyInstaller creates a temporary folder and stores the path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Falls back to the directory where main.py is located (src/)
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, relative_path)

# Absolute path to the transparent overlay image located in src/assets/
OVERLAY_PATH = resource_path("assets/overlay.png")
# ==============================================================================

def create_polaroid(photo_path):
    try:
        img_original = Image.open(photo_path)
        if img_original.mode in ('RGBA', 'LA') or (img_original.mode == 'P' and 'transparency' in img_original.info):
            img_original = img_original.convert('RGB')
    except Exception as e:
        return None

    # Creates the white Polaroid background
    polaroid = Image.new('RGB', (POLAROID_WIDTH, POLAROID_HEIGHT), 'white')
    adjusted_photo = ImageOps.pad(img_original, (PHOTO_WIDTH, PHOTO_HEIGHT), color="white", centering=(0.5, 0.5))
    polaroid.paste(adjusted_photo, (MARGIN_X, MARGIN_Y))
    return polaroid

def assemble_polaroid(photo1_path, photo2_path, output_path, overlay_path=None):
    # Creates the base sheet in RGBA mode with a solid white background to support proper transparency blending
    sheet = Image.new('RGBA', (PAPER_WIDTH, PAPER_HEIGHT), (255, 255, 255, 255))

    pol1 = create_polaroid(photo1_path)
    pol2 = create_polaroid(photo2_path)

    if not pol1 or not pol2:
        return False

    # Centering calculations to fit two Polaroids side by side
    spacing_x = (PAPER_WIDTH - (POLAROID_WIDTH * 2)) // 3
    spacing_y = (PAPER_HEIGHT - POLAROID_HEIGHT) // 2

    # Pastes the polaroids onto the base sheet
    sheet.paste(pol1.convert('RGBA'), (spacing_x, spacing_y))
    sheet.paste(pol2.convert('RGBA'), (spacing_x * 2 + POLAROID_WIDTH + 6, spacing_y))

    # Applies the transparent overlay on top of everything using alpha composite
    if overlay_path and os.path.exists(overlay_path):
        try:
            overlay_img = Image.open(overlay_path).convert('RGBA')

            if overlay_img.size != (PAPER_WIDTH, PAPER_HEIGHT):
                overlay_img = overlay_img.resize((PAPER_WIDTH, PAPER_HEIGHT), Image.Resampling.LANCZOS)

            sheet = Image.alpha_composite(sheet, overlay_img)
        except Exception as e:
            print(f"Error applying transparent overlay: {e}")

    # Converts back to RGB right before saving as a high-quality JPG file
    final_image = sheet.convert('RGB')
    final_image.save(output_path, quality=98, dpi=(DPI, DPI))
    return True

def main():
    # Captures the folder path dropped onto the executable
    arguments = sys.argv[1:]
    if not arguments:
        return

    dropped_path = arguments[0]

    if not os.path.isdir(dropped_path):
        return

    target_folder = dropped_path

    files_in_folder = os.listdir(target_folder)
    original_photos_paths = []

    for file_name in files_in_folder:
        full_path = os.path.join(target_folder, file_name)
        if os.path.isfile(full_path) and file_name.lower().endswith(VALID_EXTENSIONS):
            original_photos_paths.append(full_path)

    if not original_photos_paths:
        return

    # Creates the 'Ñ' folder inside the target directory to move original source files later
    folder_n = os.path.join(target_folder, "Ñ")
    os.makedirs(folder_n, exist_ok=True)

    # Process photos in pairs
    for i in range(0, len(original_photos_paths), 2):
        if i + 1 < len(original_photos_paths):
            f1 = original_photos_paths[i]
            f2 = original_photos_paths[i+1]
            output_name = f"Pol_{i//2 + 1}.jpg"
        else:
            # Handles odd numbers by duplicating the same photo to complete the pair
            f1 = original_photos_paths[i]
            f2 = original_photos_paths[i]
            output_name = f"Pol_{i//2 + 1}.jpg"

        final_output_path = os.path.join(target_folder, output_name)

        # Generates the final sheet layout
        assemble_polaroid(f1, f2, final_output_path, OVERLAY_PATH)

    # Moves original photos into the 'Ñ' backup folder to clean up the workspace directory
    for photo_path in original_photos_paths:
        try:
            file_name = os.path.basename(photo_path)
            final_destination = os.path.join(folder_n, file_name)
            shutil.move(photo_path, final_destination)
        except Exception as e:
            print(f"Could not move photo {photo_path}: {e}")

if __name__ == "__main__":
    main()
