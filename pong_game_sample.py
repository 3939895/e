import pyxel
import math
import random

score = 0

# 画面サイズ
W = 160
H = 120

# プレイヤー（パドル）
pad_x = 70.0
pad_y = 110
pad_w = 20
pad_h = 4
pad_speed = 2.0
pad_flash = 0  # パドルが光る残りフレーム数

# ボールの設定
ball_r = 2
ball_speed = 1.5
ball_x = pad_x + pad_w / 2
ball_y = float(pad_y - ball_r)
vx = 0.0
vy = 0.0

# 発射状態フラグ
is_launched = False

# 演出用リスト・変数
trail = []      # ボールの残像
particles = []  # ヒット時の火花 [x, y, vx, vy, life, color]
shake_timer = 0 # 画面揺れタイマー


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
    angle = math.radians(-60)
    vx = ball_speed * math.cos(angle)
    vy = ball_speed * math.sin(angle)


def spawn_particles(x, y, count, is_high_combo=False):
    # 打ち返した位置から火花を散らす
    for _ in range(count):
        ang = random.uniform(-math.pi, 0)  # 上方向に拡散
        # 10コンボ以上は飛び散るスピードと生存時間を強化
        if is_high_combo:
            spd = random.uniform(1.0, 3.8)
            life = random.randint(15, 30)
        else:
            spd = random.uniform(0.8, 2.5)
            life = random.randint(10, 20)

        pvx = math.cos(ang) * spd
        pvy = math.sin(ang) * spd
        col = random.choice([7, 9, 10])  # 白・オレンジ・黄色
        particles.append([x, y, pvx, pvy, life, col])


def update():
    global pad_x, pad_speed, pad_flash, ball_x, ball_y, vx, vy
    global score, trail, ball_speed, shake_timer

    # --- 演出タイマーの更新 ---
    if shake_timer > 0:
        shake_timer -= 1
    if pad_flash > 0:
        pad_flash -= 1

    # パーティクル（ヒット時の火花）の移動
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[3] += 0.08  # わずかに重力で落ちる
        p[4] -= 1
        if p[4] <= 0:
            particles.remove(p)

    # --- パドルの操作 ---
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

    # --- 残像の記録（10コンボ以上で残像が長くなる） ---
    max_trail = 5 if score < 10 else min(12, 6 + (score - 10) // 2)
    trail.append((ball_x, ball_y))
    while len(trail) > max_trail:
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

        # ボール・パドルの加速
        old_speed = ball_speed
        ball_speed += 0.1
        ratio = ball_speed / old_speed
        vx *= ratio
        vy *= ratio
        pad_speed = min(5.0, pad_speed + 0.15)

        # --- ラリー演出の発動 ---
        pad_flash = 6

        # 5コンボ以上から画面を揺らす
        if score >= 5:
            shake_timer = min(10, 3 + (score - 5) // 3)

        # 10コンボ以上で火花を大幅に増量（30個〜最大60個）
        if score >= 10:
            spark_count = min(60, 30 + (score - 10) * 3)
            spawn_particles(ball_x, pad_y, spark_count, is_high_combo=True)
        else:
            spawn_particles(ball_x, pad_y, 5, is_high_combo=False)

    # --- 下に落ちたらリセット ---
    if ball_y - ball_r > H:
        score = 0
        ball_speed = 1.5
        pad_speed = 2.0
        shake_timer = 0
        particles.clear()
        reset_ball()


def draw():
    # 画面揺れ（カメラオフセット）の適用
    if shake_timer > 0:
        ox = random.randint(-2, 2)
        oy = random.randint(-2, 2)
        pyxel.camera(ox, oy)
    else:
        pyxel.camera(0, 0)

    pyxel.cls(0)

    # スコア表示（10回以上でコンボ表示と強調色）
    score_col = 10 if score >= 10 else 7
    pyxel.text(5, 5, "SCORE: " + str(score), score_col)
    if score >= 10:
        pyxel.text(5, 13, "COMBO x" + str(score) + "!", 9)

    # 発射前のガイド表示
    if not is_launched:
        pyxel.text(46, 65, "PRESS SPACE", 7)

    # パドル（ヒット直後は黄色く光る）
    p_col = 10 if pad_flash > 0 else 7
    pyxel.rect(round(pad_x), pad_y, pad_w, pad_h, p_col)

    # パーティクル（火花）の描画
    for px, py, _, _, _, pcol in particles:
        pyxel.pset(round(px), round(py), pcol)

    # ボールの残像（色は10のまま固定）
    if is_launched:
        for i, (tx, ty) in enumerate(trail):
            r = 1 if i >= len(trail) // 2 else 0
            pyxel.circ(round(tx), round(ty), r, 10)

    # ボール本体
    pyxel.circ(round(ball_x), round(ball_y), ball_r, 10)


pyxel.init(W, H, title="PONG Sample", fps=60)
pyxel.run(update, draw)
