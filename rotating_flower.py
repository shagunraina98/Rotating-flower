

import math
import sys
import pygame
import pygame.gfxdraw
from pygame import Surface
import colorsys

WIDTH, HEIGHT = 600, 600
FPS = 60
PETAL_COUNT = 12

BG_COLOR = (245,250,255)
PETAL_INNER = (255,200,220)
PETAL_OUTER = (180,20,120)
CENTER_IN = (255, 230, 80)
CENTER_OUT = (220, 110, 20)
OUTLINE_COLOR = (120,30,80)
TEXT_COLOR = (20, 20, 20)

MIN_DIM = min(WIDTH, HEIGHT)
PETAL_LENGTH = MIN_DIM // 3
PETAL_WIDTH = max(24, PETAL_LENGTH // 3)
CENTER_RADIUS = MIN_DIM // 12

rotation_speed = 60.0

def lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )

def draw_petal(base_surf: Surface, center, angle_deg, length=PETAL_LENGTH, width=PETAL_WIDTH, inner_color=None, outer_color=None):
    pad = 4
    petal_surf = pygame.Surface((length + pad * 2, width + pad * 2), pygame.SRCALPHA)
    steps = 14
    for i in range(steps):
        t = i / (steps - 1)
        if inner_color is None:
            inner_color = PETAL_INNER
        if outer_color is None:
            outer_color = PETAL_OUTER
        col = lerp_color(inner_color, outer_color, t)
        step_length = int(length * (0.6 + 0.4 * t))
        step_width = int(width * (0.7 + 0.6 * (1 - abs(0.5 - t))))
        x = pad
        y = (petal_surf.get_height() - step_width) // 2
        ellipse_rect = pygame.Rect(x, y, step_length, step_width)
        pygame.draw.ellipse(petal_surf, col, ellipse_rect)
    pygame.draw.ellipse(petal_surf, OUTLINE_COLOR, pygame.Rect(pad, (petal_surf.get_height() - width) // 2, length, width), 2)
    rotated = pygame.transform.rotozoom(petal_surf, -angle_deg, 1.0)
    angle_rad = math.radians(angle_deg)
    offset = length * 0.25
    dx = math.cos(angle_rad) * offset
    dy = math.sin(angle_rad) * offset
    rx, ry = rotated.get_size()
    blit_pos = (int(center[0] + dx - rx // 2), int(center[1] + dy - ry // 2))
    base_surf.blit(rotated, blit_pos)

def draw_center(base_surf: Surface, center, radius=CENTER_RADIUS):
    cx, cy = center
    steps = max(12, radius // 2)
    for i in range(steps, 0, -1):
        t = i / steps
        col = lerp_color(CENTER_IN, CENTER_OUT, 1 - t)
        alpha = int(200 * (t ** 0.8))
        surf = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*col, alpha), (radius + 2, radius + 2), int(radius * t))
        base_surf.blit(surf, (cx - radius - 2, cy - radius - 2), special_flags=pygame.BLEND_PREMULTIPLIED)
    pygame.gfxdraw.aacircle(base_surf, cx, cy, radius, (160, 80, 20))
    pygame.gfxdraw.filled_circle(base_surf, cx, cy, 2, (255, 240, 160))
    # decorative tiny dots inside the center for texture
    dot_count = max(12, radius * 2)
    golden_angle = math.pi * (3 - math.sqrt(5))
    for i in range(dot_count):
        r = (radius - 4) * math.sqrt(i / dot_count) * 0.85
        theta = i * golden_angle
        dx = int(r * math.cos(theta))
        dy = int(r * math.sin(theta))
        dot_color = lerp_color((220, 140, 20), (255, 245, 180), (i % 5) / 4)
        pygame.gfxdraw.filled_circle(base_surf, cx + dx, cy + dy, 1, dot_color)

def draw_flower(surface: Surface, center, angle_deg, petal_count=PETAL_COUNT):
    cx, cy = center
    for i in range(petal_count):
        per_angle = angle_deg + i * (360.0 / petal_count)
        h = i / petal_count
        s_inner = 0.35
        v_inner = 1.0
        s_outer = 0.8
        v_outer = 0.7
        r1, g1, b1 = colorsys.hsv_to_rgb(h, s_inner, v_inner)
        r2, g2, b2 = colorsys.hsv_to_rgb(h, s_outer, v_outer)
        inner = (int(r1 * 255), int(g1 * 255), int(b1 * 255))
        outer = (int(r2 * 255), int(g2 * 255), int(b2 * 255))
        draw_petal(surface, (cx, cy), per_angle, inner_color=inner, outer_color=outer)
    draw_center(surface, (cx, cy))

def main():
    global rotation_speed
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rotating Flower - Computer Graphics Project")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 22)
    big_font = pygame.font.SysFont(None, 28)
    paused = False
    angle = 0.0
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / (HEIGHT - 1)
        col = lerp_color((255,255,255), BG_COLOR, t)
        pygame.draw.line(bg, col, (0, y), (WIDTH, y))
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_UP:
                    rotation_speed += 12.0
                elif event.key == pygame.K_DOWN:
                    rotation_speed -= 12.0
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    rotation_speed = -rotation_speed  # Reverse direction

        if not paused:
            angle += rotation_speed * dt
            angle %= 360.0
        screen.blit(bg, (0, 0))
        center = (WIDTH // 2, HEIGHT // 2)
        draw_flower(screen, center, angle, PETAL_COUNT)
        speed_text = big_font.render(f"Speed: {rotation_speed:.1f} deg/s", True, TEXT_COLOR)
        mode_text = font.render("SPACE: pause/resume   UP/DOWN: speed   ESC: quit", True, TEXT_COLOR)
        if paused:
            paused_text = big_font.render("Paused", True, (200, 40, 40))
            screen.blit(paused_text, (10, 10))
        screen.blit(speed_text, (10, HEIGHT - 40))
        screen.blit(mode_text, (10, HEIGHT - 20))
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
