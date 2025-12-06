import os
import subprocess
import platform

def copy_to_clipboard(text: str):
    """
    Copies text to clipboard across all major OS platforms.
    Falls back to printing an error if clipboard utilities are missing.
    """

    system = platform.system()

    try:
        # macOS
        if system == "Darwin":
            p = subprocess.Popen(['pbcopy'], stdin=subprocess.PIPE)
            p.communicate(text.encode())
            return

        # Linux (requires xclip or xsel)
        elif system == "Linux":
            if _command_exists("xclip"):
                p = subprocess.Popen(['xclip', '-selection', 'clipboard'], stdin=subprocess.PIPE)
                p.communicate(text.encode())
                return
            elif _command_exists("xsel"):
                p = subprocess.Popen(['xsel', '--clipboard', '--input'], stdin=subprocess.PIPE)
                p.communicate(text.encode())
                return
            else:
                raise Exception("xclip/xsel not found")

        # Windows
        elif system == "Windows":
            p = subprocess.Popen(['clip'], stdin=subprocess.PIPE, shell=True)
            p.communicate(text.encode())
            return

        else:
            raise Exception(f"Unsupported OS: {system}")

    except Exception as e:
        print(f"[Clipboard Error] Could not copy to clipboard: {e}")


def _command_exists(cmd: str) -> bool:
    """
    Helper to check if a command exists on system PATH.
    Works for Linux xclip/xsel detection.
    """
    return any(
        os.access(os.path.join(path, cmd), os.X_OK)
        for path in os.getenv("PATH", "").split(os.pathsep)
    )
