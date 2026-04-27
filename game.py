import pygame
import sys
import random
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tank 390")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

# ===== DIFFICULTY =====
difficulties = {
    "super easy": {"enemy_count": 5, "enemy_dmg": 1, "boss_hp": 100, "boss_rate": 15},
    "easy": {"enemy_count": 7, "enemy_dmg": 2, "boss_hp": 200, "boss_rate": 12},
    "normal": {"enemy_count": 10, "enemy_dmg": 3, "boss_hp": 400, "boss_rate": 10},
    "hard": {"enemy_count": 20, "enemy_dmg": 4, "boss_hp": 800, "boss_rate": 7},
    "impossible": {"enemy_count": 25, "enemy_dmg": 10, "boss_hp": 8000, "boss_rate": 8}
}

difficulty_keys = list(difficulties.keys())
selected = 0
difficulty = None

# ===== SPAWN =====
def spawn_enemy(existing):
    while True:
        rect = pygame.Rect(random.randint(200, 750), random.randint(50, 300), 40, 40)
        if all(not rect.colliderect(e["rect"]) for e in existing):
            return rect

# ===== RESET =====
def reset_game():
    global tank, bullets, enemies, enemy_bullets, boss_bullets
    global boss, boss_hp, player_hp, game_state
    global angle, boss_shoot_timer, pattern, pattern_timer

    tank = pygame.Rect(100, 400, 40, 40)
    bullets = []
    enemies = []
    enemy_bullets = []
    boss_bullets = []

    for i in range(difficulties[difficulty]["enemy_count"]):
        enemies.append({
            "rect": spawn_enemy(enemies),
            "hp": 100,
            "cooldown": random.randint(30,100)
        })

    boss = pygame.Rect(350, 50, 100, 60)
    boss_hp = difficulties[difficulty]["boss_hp"]

    player_hp = 100

    angle = 0
    boss_shoot_timer = 0
    pattern = 0
    pattern_timer = 0

    game_state = "playing"

def draw_text(text, x, y):
    img = font.render(text, True, (255,255,255))
    screen.blit(img, (x,y))

# ===== MAIN LOOP =====
game_state = "menu"

while True:
    screen.fill((20,20,20))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            # MENU
            if game_state == "menu":
                if event.key == pygame.K_w:
                    selected = (selected - 1) % len(difficulty_keys)
                if event.key == pygame.K_s:
                    selected = (selected + 1) % len(difficulty_keys)
                if event.key == pygame.K_RETURN:
                    difficulty = difficulty_keys[selected]
                    reset_game()
                if event.key == pygame.K_h:
                    game_state = "help"

            # HELP
            elif game_state == "help":
                if event.key == pygame.K_ESCAPE:
                    game_state = "menu"

            # GAME
            elif event.key == pygame.K_SPACE and game_state in ["playing","boss"]:
                bullets.append(pygame.Rect(tank.x+15, tank.y, 10, 10))

            elif event.key == pygame.K_r and game_state in ["gameover","ending"]:
                game_state = "menu"

    keys = pygame.key.get_pressed()

    # ===== MENU =====
    if game_state == "menu":
        draw_text("Select Difficulty (W/S + Enter)", 200, 130)
        draw_text("Press H for Controls", 240, 170)

        for i, d in enumerate(difficulty_keys):
            color = (255,255,0) if i == selected else (200,200,200)
            text = font.render(d, True, color)
            screen.blit(text, (300, 220 + i*40))

    # ===== HELP =====
    elif game_state == "help":
        draw_text("=== CONTROLS ===", 300, 120)
        draw_text("Move: WASD or Arrow Keys", 250, 180)
        draw_text("Shoot: SPACE", 300, 220)
        draw_text("Restart: R", 300, 260)
        draw_text("Back: ESC", 300, 300)

    # ===== PLAYING =====
    elif game_state == "playing":
        pygame.draw.rect(screen, (0,255,0), tank)
        draw_text(f"HP: {player_hp}", 10, 10)

        if keys[pygame.K_w] or keys[pygame.K_UP]: tank.y -= 5
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: tank.y += 5
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: tank.x -= 5
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: tank.x += 5

        for enemy in enemies:
            pygame.draw.rect(screen, (255,0,0), enemy["rect"])

            if random.random() < 0.02:
                bullet = pygame.Rect(enemy["rect"].x+15, enemy["rect"].y+40, 10, 10)
                enemy_bullets.append(bullet)

        for b in bullets[:]:
            b.y -= 10
            pygame.draw.rect(screen, (255,255,0), b)

            for enemy in enemies:
                if b.colliderect(enemy["rect"]):
                    enemy["hp"] -= 50
                    if enemy["hp"] <= 0:
                        enemies.remove(enemy)
                    if b in bullets:
                        bullets.remove(b)
                    break

        for eb in enemy_bullets[:]:
            eb.y += 2
            pygame.draw.rect(screen, (255,100,100), eb)

            if eb.colliderect(tank):
                player_hp -= difficulties[difficulty]["enemy_dmg"]
                enemy_bullets.remove(eb)

        if player_hp <= 0:
            game_state = "gameover"

        if len(enemies) == 0:
            game_state = "boss"

    # ===== BOSS =====
    elif game_state == "boss":
        pygame.draw.rect(screen, (0,255,0), tank)
        pygame.draw.rect(screen, (200,200,200), boss)

        draw_text(f"HP: {player_hp}", 10, 10)
        draw_text(f"Boss: {boss_hp}", 10, 40)

        if keys[pygame.K_w] or keys[pygame.K_UP]: tank.y -= 5
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: tank.y += 5
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: tank.x -= 5
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: tank.x += 5

        pattern_timer += 1
        if pattern_timer > 180:
            pattern = random.randint(0,2)
            pattern_timer = 0

        boss_shoot_timer += 1

        if pattern == 0:
            if boss_shoot_timer % difficulties[difficulty]["boss_rate"] == 0:
                for i in range(0, 360, 60):
                    rad = math.radians(i)
                    dx = math.cos(rad) * 3
                    dy = math.sin(rad) * 3
                    boss_bullets.append([pygame.Rect(boss.x+50, boss.y+30, 6, 6), dx, dy])

        elif pattern == 1:
            if boss_shoot_timer % 6 == 0:
                rad = math.radians(angle)
                dx = math.cos(rad) * 4
                dy = math.sin(rad) * 4
                boss_bullets.append([pygame.Rect(boss.x+50, boss.y+30, 6, 6), dx, dy])
                angle += 8

        elif pattern == 2:
            if boss_shoot_timer % 15 == 0:
                for dx in [-3,0,3]:
                    boss_bullets.append([pygame.Rect(boss.x+50, boss.y+40, 6, 6), dx, 5])

        for bb in boss_bullets[:]:
            bb[0].x += bb[1]
            bb[0].y += bb[2]
            pygame.draw.rect(screen, (255,0,255), bb[0])

            if bb[0].colliderect(tank):
                player_hp -= difficulties[difficulty]["enemy_dmg"]
                boss_bullets.remove(bb)

            if bb[0].y > HEIGHT or bb[0].x < 0 or bb[0].x > WIDTH:
                boss_bullets.remove(bb)

        if len(boss_bullets) > 200:
            boss_bullets = boss_bullets[-400:]

        for b in bullets[:]:
            b.y -= 10
            pygame.draw.rect(screen, (255,255,0), b)

            if b.colliderect(boss):
                boss_hp -= 50
                bullets.remove(b)

        if player_hp <= 0:
            game_state = "gameover"

        if boss_hp <= 0:
            game_state = "ending"

    # ===== END =====
    elif game_state == "ending":
        draw_text("VICTORY!", 320, 250)
        draw_text("Press R to Menu", 260, 320)

    elif game_state == "gameover":
        draw_text("GAME OVER", 300, 250)
        draw_text("Press R to Menu", 260, 320)

    pygame.display.flip()
    clock.tick(60)