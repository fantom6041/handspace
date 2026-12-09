# Hand Mouse

A small Windows desktop prototype that tracks one hand through your webcam. Move your index fingertip to guide the pointer; pinch index finger and thumb to click.

## Run

1. Install Python 3.10–3.12 (MediaPipe support varies by Python version).
2. In this folder, run `python -m pip install -r requirements.txt`.
3. Run `python app.py` and allow webcam access.
4. Try it in preview mode first. Enable **فعال‌کردن کنترل واقعی ماوس** to move/click.

To move a window, drag its title bar with the pointer. The app does not directly move windows yet. PyAutoGUI's corner fail-safe is enabled; moving the pointer to the top-left corner aborts control.
