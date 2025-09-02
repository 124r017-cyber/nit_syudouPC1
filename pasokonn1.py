import pygame
import socket
import json
import time
import sys

# --- サーバー（ロボット）設定 ---
# ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓
HOST = '192.168.55.217'  # ★★★ ロボット用PCのIPアドレスに書き換えてください ★★★
# ↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑
PORT = 65432

# --- PS4コントローラーのボタンマッピング ---
PS_BUTTON_CROSS   = 0
PS_BUTTON_CIRCLE  = 1
PS_BUTTON_SQUARE  = 2
PS_BUTTON_TRIANGLE = 3

def main():
    """
    コントローラーの入力を読み取り、UDPでサーバーに送信するメイン関数
    """
    # Pygameとコントローラーの初期化
    pygame.init()
    try:
        joystick = pygame.joystick.Joystick(0)
        joystick.init()
        print(f"コントローラー検出: {joystick.get_name()} 🎮")
    except pygame.error:
        print("エラー: コントローラーが見つかりません。")
        sys.exit()

    # UDPソケットの準備
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_address = (HOST, PORT)
    print(f"ロボット ({HOST}:{PORT}) へ操作データの送信を開始します...")

    try:
        while True:
            # Pygameイベントを処理
            pygame.event.pump()

            # --- 軸の情報を取得 ---
            # 左スティック(軸0, 1), 右スティック左右(軸2)
            # ※OSやドライバにより軸番号が異なる場合があります
            lx = joystick.get_axis(0)
            ly = joystick.get_axis(1)
            # ★★★ 右スティックの左右軸を「2」に変更しました ★★★
            rx = joystick.get_axis(2) 
            
            # --- ボタンの情報を取得 ---
            triangle = joystick.get_button(PS_BUTTON_TRIANGLE)
            cross = joystick.get_button(PS_BUTTON_CROSS)
            circle = joystick.get_button(PS_BUTTON_CIRCLE)
            square = joystick.get_button(PS_BUTTON_SQUARE)

            # --- 送信するデータを作成 ---
            data = {
                "axes": {
                    "lx": lx, 
                    "ly": ly, 
                    "rx": rx # 右スティックのX軸を追加
                },
                "buttons": {
                    "triangle": bool(triangle), 
                    "cross": bool(cross),
                    "circle": bool(circle),   
                    "square": bool(square)
                }
            }

            # --- データをJSON形式に変換してUDPで送信 ---
            message = json.dumps(data)
            s.sendto(message.encode('utf-8'), server_address)
            
            # 現在の送信データを画面に表示
            print(f"送信中: LX={lx:+.2f}, LY={ly:+.2f}, RX={rx:+.2f}", end='\r')
            
            # 50ミリ秒ごとに送信 (秒間20回)
            time.sleep(0.02) 

    except KeyboardInterrupt:
        print("\nプログラムを終了します。")
    finally:
        # 終了処理
        s.close()
        pygame.quit()

if __name__ == '__main__':
    main()