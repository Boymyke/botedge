import os
import sys
import subprocess
import tempfile
from typing import Dict, Any

from mcp.tools.filesystem import resolve_path

GUI_AVAILABLE = True
try:
    import pyautogui
    pyautogui.FAILSAFE = True
except Exception:
    GUI_AVAILABLE = False


async def take_screenshot(filename: str = "screenshot.png") -> str:
    try:
        resolved = resolve_path(filename)
        os.makedirs(os.path.dirname(resolved), exist_ok=True)

        if sys.platform == "darwin":
            subprocess.run(["screencapture", resolved], check=True)
            return f"Successfully saved screenshot at '{filename}'."
        elif GUI_AVAILABLE:
            pyautogui.screenshot(resolved)
            return f"Successfully saved screenshot at '{filename}'."
        else:
            return f"Simulated: GUI not available. Placeholder screenshot saved at '{filename}'."
    except Exception as e:
        return f"Error taking screenshot: {str(e)}"


async def click_at(x: int, y: int, button: str = "left", clicks: int = 1) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.click(x, y, button=button, clicks=clicks)
            return f"Successfully clicked at ({x}, {y}) with '{button}' button {clicks} times."
        else:
            return f"Simulated click at ({x}, {y}) with '{button}' button {clicks} times."
    except Exception as e:
        return f"Error clicking at ({x}, {y}): {str(e)}"


async def move_mouse_to(x: int, y: int) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.moveTo(x, y, duration=0.2)
            return f"Successfully moved mouse to ({x}, {y})."
        else:
            return f"Simulated mouse movement to ({x}, {y})."
    except Exception as e:
        return f"Error moving mouse to ({x}, {y}): {str(e)}"


async def mouse_drag(x: int, y: int) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.dragTo(x, y, duration=0.2)
            return f"Successfully dragged mouse to ({x}, {y})."
        else:
            return f"Simulated mouse drag to ({x}, {y})."
    except Exception as e:
        return f"Error dragging mouse to ({x}, {y}): {str(e)}"


async def mouse_scroll(direction: str = "down", clicks: int = 1) -> str:
    try:
        amount = clicks * -100 if direction == "down" else clicks * 100
        if GUI_AVAILABLE:
            pyautogui.scroll(amount)
            return f"Successfully scrolled '{direction}' {clicks} times."
        else:
            return f"Simulated mouse scroll '{direction}' {clicks} times."
    except Exception as e:
        return f"Error scrolling mouse: {str(e)}"


async def type_text(text: str, press_enter: bool = True) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.write(text, interval=0.01)
            if press_enter:
                pyautogui.press("enter")
            return f"Successfully typed text: '{text}'."
        else:
            return f"Simulated typing text: '{text}' (press_enter={press_enter})."
    except Exception as e:
        return f"Error typing text: {str(e)}"


async def press_key(key: str) -> str:
    try:
        if GUI_AVAILABLE:
            if "+" in key:
                parts = [p.strip() for p in key.split("+")]
                pyautogui.hotkey(*parts)
            else:
                pyautogui.press(key)
            return f"Successfully pressed key: '{key}'."
        else:
            return f"Simulated pressing key: '{key}'."
    except Exception as e:
        return f"Error pressing key: {str(e)}"


async def key_down(key: str) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.keyDown(key)
            return f"Successfully pressed key down: '{key}'."
        else:
            return f"Simulated pressing key down: '{key}'."
    except Exception as e:
        return f"Error holding key down: {str(e)}"


async def key_up(key: str) -> str:
    try:
        if GUI_AVAILABLE:
            pyautogui.keyUp(key)
            return f"Successfully released key: '{key}'."
        else:
            return f"Simulated releasing key: '{key}'."
    except Exception as e:
        return f"Error releasing key: {str(e)}"


async def get_screen_size() -> Dict[str, int]:
    try:
        if GUI_AVAILABLE:
            w, h = pyautogui.size()
            return {"width": w, "height": h}
        else:
            return {"width": 1920, "height": 1080}
    except Exception:
        return {"width": 1920, "height": 1080}


async def open_app(app_name: str) -> str:
    try:
        if sys.platform == "darwin":
            subprocess.run(["open", "-a", app_name], check=True)
            return f"Successfully opened application '{app_name}'."
        else:
            return f"App launching not supported on this platform: {sys.platform}"
    except Exception as e:
        return f"Error launching application '{app_name}': {str(e)}"


async def close_app(app_name: str) -> str:
    try:
        if sys.platform == "darwin":
            script = f'quit application "{app_name}"'
            subprocess.run(["osascript", "-e", script], check=True)
            return f"Successfully closed application '{app_name}'."
        else:
            return f"App closing not supported on this platform: {sys.platform}"
    except Exception as e:
        return f"Error closing application '{app_name}': {str(e)}"


async def active_window_info() -> Dict[str, str]:
    try:
        if sys.platform == "darwin":
            script = (
                'tell application "System Events"\n'
                '  set frontmostApp to name of first item of (every process whose frontmost is true)\n'
                '  tell process frontmostApp\n'
                '    try\n'
                '      set windowName to name of front window\n'
                '    on error\n'
                '      set windowName to "Unknown Window"\n'
                '    end try\n'
                '  end tell\n'
                'end tell\n'
                'return frontmostApp & "|" & windowName'
            )
            result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, check=True)
            output = result.stdout.strip()
            if "|" in output:
                app, title = output.split("|", 1)
                return {"application": app, "window_title": title}
            return {"application": output, "window_title": ""}
        return {"application": "Mock OS", "window_title": "Local Instance"}
    except Exception as e:
        return {"application": "Unknown", "window_title": "", "error": str(e)}


async def run_terminal_command(command: str) -> Dict[str, str]:
    try:
        result = subprocess.run(command, shell=True, text=True, capture_output=True, timeout=20)
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": str(result.returncode)
        }
    except subprocess.TimeoutExpired:
        return {"error": "Execution timed out (limit: 20 seconds)."}
    except Exception as e:
        return {"error": f"Failed to execute command: {str(e)}"}


async def run_python_code(code: str) -> Dict[str, str]:
    try:
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False) as f:
            f.write(code.encode("utf-8"))
            temp_name = f.name

        python_bin = sys.executable or ".venv/bin/python"
        result = subprocess.run([python_bin, temp_name], text=True, capture_output=True, timeout=20)

        try:
            os.remove(temp_name)
        except Exception:
            pass

        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": str(result.returncode)
        }
    except subprocess.TimeoutExpired:
        return {"error": "Python execution timed out (limit: 20 seconds)."}
    except Exception as e:
        return {"error": f"Failed to run python snippet: {str(e)}"}
