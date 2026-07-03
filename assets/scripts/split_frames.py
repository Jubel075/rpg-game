from PIL import Image
import os

def split_sprite_sheet(image_path, output_dir, rows, cols):
    try:
        img = Image.open(image_path)
        img_width, img_height = img.size
        print(f"Image loaded successfully. Size: {img_width}x{img_height}")

        frame_width = img_width // cols
        frame_height = img_height // rows

        os.makedirs(output_dir, exist_ok=True)

        frame_count = 0
        for row in range(rows):
            for col in range(cols):
                left = col * frame_width
                upper = row * frame_height
                right = left + frame_width
                lower = upper + frame_height

                frame = img.crop((left, upper, right, lower))

                frame_filename = os.path.join(output_dir, f"frame_{frame_count:02d}.png")
                frame.save(frame_filename)
                frame_count += 1

        print(f"Success! {frame_count} frames saved in '{output_dir}'.")

    except FileNotFoundError:
        print(f"Error: Could not find '{image_path}'. Make sure the file name is correct.")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    ROWS = 2
    COLS = 3

    INPUT_IMAGE = os.path.join("assets", "scripts", "idle_animation_set.png")
    OUTPUT_DIR = os.path.join("assets", "idle_animation")

    split_sprite_sheet(INPUT_IMAGE, OUTPUT_DIR, ROWS, COLS)