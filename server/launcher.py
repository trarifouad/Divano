import multiprocessing
import uvicorn
import time
import socket


def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("localhost", port)) == 0


def run_server():
    """Function to run the uvicorn server"""
    uvicorn.run("server.main:app", host="127.0.0.1", port=8000, log_level="info")


class ServerLauncher:
    def __init__(self):
        self.process = None

    def start(self):
        """Starts the FastAPI server in a separate process"""
        if is_port_in_use(8000):
            print("⚠️ Port 8000 already in use, assuming server is already running.")
            return

        self.process = multiprocessing.Process(target=run_server, daemon=True)
        self.process.start()

        # Wait a bit for the server to start
        attempts = 0
        while not is_port_in_use(8000) and attempts < 10:
            time.sleep(0.5)
            attempts += 1

        if is_port_in_use(8000):
            print("✅ FastAPI server started successfully on port 8000")
        else:
            print("❌ Failed to start FastAPI server")

    def stop(self):
        """Stops the FastAPI server"""
        if self.process and self.process.is_alive():
            self.process.terminate()
            self.process.join()
            print("🛑 FastAPI server stopped")
