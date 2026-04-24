import subprocess
import threading
import time
import requests
import signal
import sys
from flask import Flask, request, jsonify
import traceback

app = Flask(__name__)

ollama_process = None


# -----------------------------
# Ollamaサーバー起動（別スレッド）
# -----------------------------
def start_ollama():
    global ollama_process
    print("Starting Ollama server...")

    # ollama serve を起動
    ollama_process = subprocess.Popen(
        ["ollama", "serve"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # 起動待ち
    time.sleep(3)
    print("Ollama server started")


# -----------------------------
# Ollamaへリクエスト
# -----------------------------
def query_ollama(prompt):
    url = "http://localhost:11434/api/generate"
    try:
        response = requests.post(url, json={
            "model": "gemma2:2b",
            "prompt": prompt,
            "stream": False
        })
        print(f"ollamaからの回答...\n{response.text}") 

        return response.json()["response"]
    except :
        return traceback.format_exc()


# -----------------------------
# Flaskエンドポイント
# -----------------------------
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    prompt = data.get("prompt", "")

    try:
        result = query_ollama(prompt)
        return jsonify({"response": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# 終了処理（Ollama停止）
# -----------------------------
def shutdown_ollama():
    global ollama_process
    if ollama_process:
        print("Stopping Ollama server...")
        ollama_process.terminate()
        ollama_process.wait()
        print("Ollama server stopped")


def signal_handler(sig, frame):
    print("Shutting down...")
    shutdown_ollama()
    sys.exit(0)


def run_flask_server():
    app.run(host="localhost", port=5000)

def shutdown_ai_api_server():
    shutdown_ollama()
    func = request.environ.get('werkzeug.server.shutdown')
    if func is None:
        raise RuntimeError('Not running with the Werkzeug Server')
    print("Shutting down Flask server...")
    func()

    



# -----------------------------
# メイン処理
# -----------------------------
if __name__ == "__main__":
    # Ctrl+C で安全終了
    signal.signal(signal.SIGINT, signal_handler)

    # Ollamaを別スレッドで起動
    thread = threading.Thread(target=start_ollama)
    thread.start()

    # Flask起動
    # app.run(host="0.0.0.0", port=5000)
    flask_thread = threading.Thread(target=run_flask_server)
    flask_thread.start()

    question = input("なにか入力してください: ")

    while question != "exit" and question != "quit":
        
        question = input("なにか入力してください: ")
        output = query_ollama(question)
        print("Ollamaの回答:", output)

    print("Exiting...")
    shutdown_ai_api_server()
    sys.exit(0)