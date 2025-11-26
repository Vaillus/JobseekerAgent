import time
import os
import threading
from flask import Blueprint, jsonify

bp = Blueprint("system", __name__)


def _kill_server_process():
    """
    Helper function to kill the server process.
    Waits 1 second to allow the response to be sent.
    """
    print("Stopping server in 1 second...")
    time.sleep(1)
    os._exit(0)  # Forcefully kills the process


@bp.route('/shutdown', methods=['POST'])
def shutdown():
    """
    Route to shut down the server.
    Uses a separate thread to kill the process after a short delay,
    allowing the request to return successfully first.
    """
    # Start the killer thread
    threading.Thread(target=_kill_server_process).start()
    
    return jsonify({"status": "success", "message": "Server is shutting down..."})

