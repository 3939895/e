import pyxel

score = 0

# 画面サイズ
W = 160
H = 120

# プレイヤー（パドル）
pad_x = 70
pad_y = 110
pad_w = 20
pad_h = 4

# ボールの位置と速さ（小数で管理）
ball_x = 50.0
ball_y = 50.0
vx = 1.5
vy = 1.5

def update():
    global pad_x, ball_x, ball_y, vx, vy, score

    # --- パドルの操作 ---
    if pyxel.btn(pyxel.KEY_LEFT):
        pad_x -= 2
    if pyxel.btn(pyxel.KEY_RIGHT):
        pad_x += 2

    pad_x = max(0, min(W - pad_w, pad_x))

    # --- ボールの移動 ---
    ball_x += vx
    ball_y += vy

    # --- 壁との反射 ---
    if ball_x <= 0:
        ball_x = 0
        vx = abs(vx)

    if ball_x >= W - 3:
        ball_x = W - 3
        vx = -abs(vx)

    if ball_y <= 0:
        ball_y = 0
        vy = abs(vy)

    # --- パドルとの当たり判定 ---
    if (vy > 0 and
        ball_x + 3 > pad_x and
        ball_x < pad_x + pad_w and
        ball_y + 3 >= pad_y and
        ball_y <= pad_y + pad_h):

        vy = -abs(vy)
        ball_y = pad_y - 3
        score += 1

    # --- 下に落ちたらリセット ---
    if ball_y > H:
        ball_x = 50.0
        ball_y = 50.0
        vx = 1.5
        vy = 1.5


def draw():
    pyxel.cls(0)

    # スコア
    pyxel.text(5, 5, "SCORE: " + str(score), 7)

    # パドル
    pyxel.rect(pad_x, pad_y, pad_w, pad_h, 7)

    # ボール（描画時に整数に変換）
    pyxel.rect(int(ball_x), int(ball_y), 3, 3, 10)


pyxel.init(W, H, title="PONG Sample")
pyxel.run(update, draw)
