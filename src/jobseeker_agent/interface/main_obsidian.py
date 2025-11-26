import sys
import webbrowser
import threading
import os
import urllib.parse  # <--- Added for URI encoding
from pathlib import Path
from flask import Flask

print("--- Script starting ---")

# Add project root to Python path
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root / "src"))
print(f"Project root added to sys.path: {project_root}")

from jobseeker_agent.interface.blueprints.reviewer import bp as reviewer_bp
from jobseeker_agent.interface.blueprints.customizer import bp as customizer_bp
from jobseeker_agent.interface.blueprints.system import bp as system_bp

print("--- Initializing Flask App ---")
# Get the interface directory path
interface_path = Path(__file__).resolve().parent

# Create Flask app with template and static folders
app = Flask(
    __name__,
    template_folder=str(interface_path / "templates"),
    static_folder=str(interface_path / "static"),
)

# Register blueprints
app.register_blueprint(reviewer_bp)  # No prefix - it's at the root
app.register_blueprint(customizer_bp, url_prefix="/customizer")
app.register_blueprint(system_bp)  # Register system routes (at root level)

# Disable caching for development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

print("Flask App initialized.")
# --- CONFIGURATION ---
# strict: The name of your vault exactly as it appears in Obsidian
VAULT_NAME = "synced_vault" 
NOTE_NAME = "JobSeeker Dashboard" # The name of the note that will open

def open_obsidian_frame():
    """
    Uses the Advanced URI plugin to trigger the Custom Frames command.
    """
    # The command name is usually "Custom Frames: Open [Name]"
    # We must URL-encode the command name.
    frame_name = "JobSeeker"
    command_name = f"Custom Frames: Open {frame_name}"
    encoded_command = urllib.parse.quote(command_name)
    
    # Construct the URI
    # This acts exactly as if you pressed Ctrl+P and typed the command
    obsidian_uri = f"obsidian://advanced-uri?commandname={encoded_command}"
    
    print(f"Triggering Obsidian Frame: {obsidian_uri}")
    webbrowser.open(obsidian_uri)

def main():
    print("--- main() function called ---")
    
    # Only trigger the browser opener from the main process
    if os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        # 1.5s delay to ensure Flask is fully ready
        threading.Timer(1.5, open_obsidian_frame).start()
        
    print("Starting the dashboard server at http://127.0.0.1:5000/")
    app.run(port=5000, debug=True)

if __name__ == "__main__":
    main()