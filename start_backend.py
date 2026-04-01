#!/usr/bin/env python3
"""
Backend Service Manager for Smart Vision Attendance System
This script ensures the Flask backend stays running and provides robust error handling.
"""

import subprocess
import time
import os
import sys
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename='backend_service.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class BackendServiceManager:
    def __init__(self):
        self.process = None
        self.restart_count = 0
        self.max_restarts = 10
        self.restart_delay = 5  # seconds

    def start_backend(self):
        """Start the Flask backend process"""
        try:
            logging.info("Starting Flask backend...")
            logging.info(f"Using Python executable: {sys.executable}")
            # Change to the correct directory
            os.chdir(os.path.dirname(os.path.abspath(__file__)))
            logging.info(f"Working directory: {os.getcwd()}")

            # Start the Flask app
            self.process = subprocess.Popen(
                [sys.executable, 'app.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL
            )

            logging.info(f"Backend started with PID: {self.process.pid}")
            
            # Wait a moment and check if process is still running
            time.sleep(2)
            if self.process.poll() is not None:
                stdout, stderr = self.process.communicate()
                logging.error(f"Backend process exited immediately with code: {self.process.returncode}")
                if stdout:
                    logging.error(f"STDOUT: {stdout.decode()}")
                if stderr:
                    logging.error(f"STDERR: {stderr.decode()}")
                return False
            
            return True

        except Exception as e:
            logging.error(f"Failed to start backend: {str(e)}")
            return False

    def stop_backend(self):
        """Stop the backend process"""
        if self.process and self.process.poll() is None:
            logging.info("Stopping backend...")
            self.process.terminate()

            # Wait for graceful shutdown
            try:
                self.process.wait(timeout=10)
                logging.info("Backend stopped gracefully")
            except subprocess.TimeoutExpired:
                logging.warning("Backend didn't stop gracefully, forcing termination")
                self.process.kill()
                self.process.wait()

    def is_backend_running(self):
        """Check if the backend is still running"""
        if self.process is None:
            return False

        return self.process.poll() is None

    def check_backend_health(self):
        """Check if backend is responding to health endpoint"""
        # First check if the process is still running
        if not self.is_backend_running():
            return False

        # Try multiple times with increasing timeout
        for attempt in range(5):
            try:
                import requests
                timeout = 3 + attempt  # 3, 4, 5, 6, 7 seconds
                response = requests.get('http://localhost:5000/health', timeout=timeout)
                if response.status_code == 200:
                    return True
            except Exception as e:
                logging.debug(f"Health check attempt {attempt + 1} failed: {str(e)}")
                time.sleep(2)  # Wait before retry

        return False

    def restart_backend(self):
        """Restart the backend if it's not responding"""
        if self.restart_count >= self.max_restarts:
            logging.error("Maximum restart attempts reached. Manual intervention required.")
            return False

        logging.warning(f"Backend not responding, restarting... (attempt {self.restart_count + 1}/{self.max_restarts})")

        self.stop_backend()
        time.sleep(self.restart_delay)

        if self.start_backend():
            self.restart_count += 1
            logging.info("Backend restarted successfully")
            return True
        else:
            logging.error("Failed to restart backend")
            return False

    def run_service(self):
        """Main service loop"""
        logging.info("Backend Service Manager started")

        # Initial start
        if not self.start_backend():
            logging.error("Failed to start backend initially")
            return

        # Wait for backend to fully start up
        logging.info("Waiting for backend to initialize...")
        time.sleep(15)  # Give Flask more time to start

        try:
            while True:
                if not self.is_backend_running():
                    logging.warning("Backend process is not running")
                    if not self.restart_backend():
                        break
                elif not self.check_backend_health():
                    logging.warning("Backend health check failed")
                    if not self.restart_backend():
                        break
                else:
                    # Reset restart count on successful health check
                    if self.restart_count > 0:
                        logging.info("Backend is healthy, resetting restart count")
                        self.restart_count = 0

                time.sleep(60)  # Check every 60 seconds instead of 30

        except KeyboardInterrupt:
            logging.info("Service interrupted by user")
        except Exception as e:
            logging.error(f"Unexpected error in service loop: {str(e)}")
        finally:
            self.stop_backend()
            logging.info("Backend Service Manager stopped")

def main():
    """Main entry point"""
    print("Smart Vision Attendance System - Backend Service Manager")
    print("=" * 60)
    print("This service will keep the Flask backend running reliably.")
    print("Press Ctrl+C to stop the service.")
    print()

    manager = BackendServiceManager()
    manager.run_service()

if __name__ == "__main__":
    main()
