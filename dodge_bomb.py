import math
import os
import random
import sys
import time

import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0)
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:#練習問題3:画面外判定
    """
    引数：こうかとんRectか爆弾Rect
    戻り値：横方向と縦方向の判定結果
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:#追加機能1:ゲームオーバー画面
    """
    ゲームオーバー画面を5秒間表示する
    引数：スクリーンSurface
    """
    black = pg.Surface((WIDTH, HEIGHT))
    black.set_alpha(200)
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))
    black.blit(txt, (400, 280))
    kk_img = pg.image.load("fig/8.png")
    black.blit(kk_img, (320, 280))
    black.blit(kk_img, (730, 280))
    screen.blit(black, (0, 0))
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:#追加機能2:爆弾の拡大と加速
    """
    爆弾の画像と加速度のリストを作成する
    戻り値：爆弾画像リストと加速度リスト
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:#追加機能3:移動方向のよる画像の切り替え
    """
    移動方向に対応する画像の辞書を作成する
    戻り値：こうかとん画像の辞書
    """
    img = pg.image.load("fig/3.png")
    img = pg.transform.flip(img, True, False)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(img, 0, 0.9),
        (5, 0): pg.transform.rotozoom(img, 0, 0.9),
        (5, -5): pg.transform.rotozoom(img, 45, 0.9),
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),
        (-5, -5): pg.transform.rotozoom(img, 135, 0.9),
        (-5, 0): pg.transform.rotozoom(img, 180, 0.9),
        (-5, 5): pg.transform.rotozoom(img, 225, 0.9),
        (0, 5): pg.transform.rotozoom(img, 270, 0.9),
        (5, 5): pg.transform.rotozoom(img, 315, 0.9)
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect,#追加機能4:追従型爆弾
                     current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    爆弾がこうSかとんに向かう方向を計算する
    引数：爆弾Rect、こうかとんRect、現在の移動方向
    戻り値：移動方向のタプル
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.sqrt(dx**2 + dy**2)

    if norm < 300:
        return current_xy

    return dx / norm * math.sqrt(50), dy / norm * math.sqrt(50)


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    kk_imgs = get_kk_imgs()
    # 爆弾の作成
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx, vy = 5, 5
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, delta in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += delta[0]
                sum_mv[1] += delta[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        kk_img = kk_imgs[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)
        idx = min(tmr//500, 9)
        bb_img = bb_imgs[idx]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)
        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
