import pyxel
import math

score = 0

# 画面サイズ
W = 160
H = 120

# プレイヤー（パドル）
pad_x = 70.0
pad_y = 110
pad_w = 20
pad_h = 4
pad_speed = 2.0  # パドルの移動速度

# ボールの設定
ball_r = 2
ball_speed = 1.5  # 全体の速さ（60fps用）
ball_x = pad_x + pad_w / 2
ball_y = float(pad_y - ball_r)
vx = 0.0
vy = 0.0

# 発射状態フラグ（Falseならパドルに乗っている状態）
is_launched = False

# 残像用の履歴リスト
trail = []


def reset_ball():
    global ball_x, ball_y, vx, vy, is_launched, trail
    is_launched = False
    ball_x = pad_x + pad_w / 2
    ball_y = float(pad_y - ball_r)
    vx = 0.0
    vy = 0.0
    trail.clear()


def launch_ball():
    global vx, vy, is_launched
    is_launched = True
    # 発射角度（-60度：右上方向へ発射）
    angle = math.radians(-60)
    vx = ball_speed * math.cos(angle)
    vy = ball_speed * math.sin(angle)


def update():
    global pad_x, pad_speed, ball_x, ball_y, vx, vy, score, trail, ball_speed

    # --- パドルの操作（pad_speedを使用） ---
    if pyxel.btn(pyxel.KEY_LEFT):
        pad_x -= pad_speed
    if pyxel.btn(pyxel.KEY_RIGHT):
        pad_x += pad_speed

    pad_x = max(0.0, min(float(W - pad_w), pad_x))

    # --- パドルに乗っている状態（発射前） ---
    if not is_launched:
        ball_x = pad_x + pad_w / 2
        ball_y = float(pad_y - ball_r)
        if pyxel.btnp(pyxel.KEY_SPACE):
            launch_ball()
        return

    # --- 残像の記録（最大5フレーム分） ---
    trail.append((ball_x, ball_y))
    if len(trail) > 5:
        trail.pop(0)

    # --- ボールの移動 ---
    ball_x += vx
    ball_y += vy

    # --- 壁との反射 ---
    if ball_x - ball_r <= 0:
        ball_x = float(ball_r)
        vx = abs(vx)

    if ball_x + ball_r >= W:
        ball_x = float(W - ball_r)
        vx = -abs(vx)

    if ball_y - ball_r <= 0:
        ball_y = float(ball_r)
        vy = abs(vy)

    # --- パドルとの当たり判定 ---
    if (vy > 0 and
        ball_x + ball_r > pad_x and
        ball_x - ball_r < pad_x + pad_w and
        ball_y + ball_r >= pad_y and
        ball_y - ball_r <= pad_y + pad_h):

        vy = -abs(vy)
        ball_y = float(pad_y - ball_r)
        score += 1

        # ボールの速度アップをvx, vyにも反映
        old_speed = ball_speed
        ball_speed += 0.1
        ratio = ball_speed / old_speed
        vx *= ratio
        vy *= ratio

        # パドルの移動速度もアップ（上限5.0）
        pad_speed = min(5.0, pad_speed + 0.15)

    # --- 下に落ちたらリセット ---
    if ball_y - ball_r > H:
        score = 0
        ball_speed = 1.5
        pad_speed = 2.0
        reset_ball()


def draw():
    pyxel.cls(0)

    # スコア
    pyxel.text(5, 5, "SCORE: " + str(score), 7)

    # 発射前のガイド表示
    if not is_launched:
        pyxel.text(46, 65, "PRESS SPACE", 7)

    # パドル
    pyxel.rect(round(pad_x), pad_y, pad_w, pad_h, 7)

    # ボールの残像（発射後のみ描画）
    if is_launched:
        for i, (tx, ty) in enumerate(trail):
            r = 1 if i >= 2 else 0
            pyxel.circ(round(tx), round(ty), r, 10)

    # ボール本体
    pyxel.circ(round(ball_x), round(ball_y), ball_r, 10)


pyxel.init(W, H, title="PONG Sample", fps=60)
pyxel.run(update, draw)
