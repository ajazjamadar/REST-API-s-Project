# Development Helper Script
# Run with: python dev.py <command>

import sys
import os
import subprocess


def run_cmd(cmd):
    """Run a shell command"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode


def main():
    if len(sys.argv) < 2:
        print("Usage: python dev.py <command>")
        print("\nAvailable commands:")
        print("  install     - Install dependencies")
        print("  run         - Run the Flask app")
        print("  test        - Run tests")
        print("  coverage    - Run tests with coverage")
        print("  format      - Format code with black")
        print("  lint        - Lint code with flake8")
        print("  docker-build - Build Docker image")
        print("  docker-run  - Run Docker container")
        sys.exit(1)
    
    command = sys.argv[1]
    
    commands = {
        "install": "pip install -r requirements.txt",
        "run": "flask run",
        "test": "pytest -v",
        "coverage": "pytest --cov=. --cov-report=html --cov-report=term",
        "format": "black .",
        "lint": "flake8 .",
        "docker-build": "docker build -t flask-smorest-api .",
        "docker-run": "docker run -dp 5000:5000 flask-smorest-api",
    }
    
    if command in commands:
        return run_cmd(commands[command])
    else:
        print(f"Unknown command: {command}")
        print(f"Available commands: {', '.join(commands.keys())}")
        sys.exit(1)


if __name__ == "__main__":
    main()
