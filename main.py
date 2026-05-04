import subprocess
import threading
import time
import requests
import signal
import sys
from flask import Flask, request, jsonify
import traceback
import os
from enum import Enum

import local_llm

app = Flask(__name__)

ollama_process = None

# class LocalLLM(Enum):
#     GEMMA2_2B = "gemma2:2b"
#     LAMMA3_1_7B = "lamma3.1-7b"

# # -----------------------------
# # Ollamaサーバー起動（別スレッド）
# # -----------------------------
# def start_ollama():
#     global ollama_process
#     print("Starting Ollama server...")

#     # ollama serve を起動
#     ollama_process = subprocess.Popen(
#         ["ollama", "serve"],
#         stdout=subprocess.PIPE,
#         stderr=subprocess.PIPE
#     )

#     # 起動待ち
#     time.sleep(3)
#     print("Ollama server started")


# # -----------------------------
# # Ollamaへリクエスト
# # -----------------------------
# def query_ollama(prompt):
#     url = "http://localhost:11434/api/generate"
#     try:
#         response = requests.post(url, json={
#             "model": "gemma2:2b",
#             "prompt": prompt,
#             "stream": False
#         })
#         print(f"ollamaからの回答...\n{response.text}") 

#         return response.json()["response"]
#     except :
#         return traceback.format_exc()


# # -----------------------------
# # Flaskエンドポイント
# # -----------------------------
# @app.route("/chat", methods=["POST"])
# def chat():
#     data = request.json
#     prompt = data.get("prompt", "")

#     try:
#         result = query_ollama(prompt)
#         return jsonify({"response": result})
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500


# # -----------------------------
# # 終了処理（Ollama停止）
# # -----------------------------
# def shutdown_ollama():
#     import subprocess
#     subprocess.run(["net", "stop", "ollama"], shell=True)

#     # global ollama_process
#     # if ollama_process:
#     #     print("Stopping Ollama server...")
#     #     ollama_process.terminate()
#     #     ollama_process.wait()
#     #     ollama_process = None
#     #     print("Ollama server stopped")


# def signal_handler(sig, frame):
#     print("Shutting down...")
#     shutdown_ollama()
#     sys.exit(0)


# def run_flask_server():
#     app.run(host="localhost", port=5000)


# @app.route("/shutdown", methods=["POST"])
# def shutdown_ai_api_server():
#     shutdown_ollama()
#     func = request.environ.get('werkzeug.server.shutdown')
#     print("Shutting down Flask server...")
#     if func is None:
#         os.kill(os.getpid(), signal.SIGINT)
#         print("message: Server shutdown requested")
#         return jsonify({"message": "Server shutdown requested"})

#     func()
#     return jsonify({"message": "Server shutting down"})

    



# -----------------------------
# メイン処理
# -----------------------------
if __name__ == "__main__":
    if local_llm.is_ollama_running():
        print("Ollama は起動しています。")
    else:
        print("Ollama は起動していません。")
        choice = input("ollamaを起動しますか？ (y/n): ")
        if choice.lower() == "y":
            print("Ollama を起動します...")
            local_llm.start_ollama()
        else:
            print("Ollama を起動せずに終了します。")
            sys.exit(0)
    import threading
    time.sleep(10)  # サーバーが完全に起動するのを待つ
    print("Ollama にクエリを送信します...")

    while True:

        resp = input("質問を入力してください: ")
        if resp.strip().lower() in ["exit", "quit", "q"]:
            print("終了します。")
            break

        # prompt = "Hello, Ollama!"
        # resp = asyncio.run(query_ollama(prompt=prompt))
        # resp = threading.Thread(target=query_ollama, args=(prompt,))
        resp = local_llm.query_ollama(prompt=resp)
        # resp.start()
        # resp.join()

        print(f"Ollamaの応答: {resp}")
