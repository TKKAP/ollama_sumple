import requests
import time
import subprocess
import traceback
from enum import Enum

import sys
import asyncio


class LocalLLM(Enum):
    GEMMA2_2B = "gemma2:2b"
    LAMMA3_1_7B = "lamma3.1-7b"


def is_ollama_running():
    try:
        # モデル一覧を取得するAPI
        url = "http://localhost:11434/api/tags"
        response = requests.get(url, timeout=1)

        # ステータスコード200なら起動中
        return response.status_code == 200

    except requests.exceptions.RequestException:
        return False
    


# -----------------------------
# Ollamaサーバー起動（別スレッド）
# -----------------------------
def start_ollama():
    global ollama_process
    print("Starting Ollama server...")
    if is_ollama_running():
        print("Ollama は既に起動しています。")
        return
    
    # ollama serve を起動
    ollama_process = subprocess.Popen(
        ["ollama", "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
        # stdout=subprocess.PIPE,
        # stderr=subprocess.PIPE
    )
    # 起動待ち
    time.sleep(3)
    print("Ollama server started")



# -----------------------------
# Ollamaへリクエスト
# -----------------------------
def _query_ollama(prompt, model=LocalLLM.GEMMA2_2B.value):
    url = "http://localhost:11434/api/generate"
    try:
        response = requests.post(url, json={
            "model": model,
            "prompt": prompt,
            "stream": False
        })
        print(f"ollamaからの回答...\n{response.text}") 

        return response.json()["response"]
    except :
        return traceback.format_exc()
    

def query_ollama(prompt, model=LocalLLM.GEMMA2_2B.value):
    # loop = asyncio.get_running_loop()
    # response = await loop.run_in_executor(None, _query_ollama, prompt, model)
    response = _query_ollama(prompt, model)
    return response
    


if __name__ == "__main__":
    if is_ollama_running():
        print("Ollama は起動しています。")
    else:
        print("Ollama は起動していません。")
        choice = input("ollamaを起動しますか？ (y/n): ")
        if choice.lower() == "y":
            thread = threading.Thread(target=start_ollama)
            thread.start()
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
        resp = query_ollama(prompt=resp)
        # resp.start()
        # resp.join()

        print(f"Ollamaの応答: {resp}")