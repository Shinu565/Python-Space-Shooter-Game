import pygame
import random
import os

pygame.init()

# Screen
WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")

clock = pygame.time.Clock()

# Colours
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 150, 255)
YELLOW = (255, 255, 0)

# Fonts
font = pygame.font.SysFont(None, 35)
big_font = pygame.font.SysFont(None, 70)
# Load Images
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

player_image = pygame.image.load(os.path.join(BASE_DIR, "images", "player.png")).convert_alpha()
player_image = pygame.transform.scale(player_image, (100, 100))

enemy_image = pygame.image.load(os.path.join(BASE_DIR, "images", "enemy.png")).convert_alpha()
enemy_image = pygame.transform.scale(enemy_image, (50, 50))

player_bullet_image = pygame.image.load(os.path.join(BASE_DIR, "images", "player_bullet.png")).convert_alpha()
player_bullet_image = pygame.transform.scale(player_bullet_image, (20, 40))

enemy_bullet_image = pygame.image.load(os.path.join(BASE_DIR, "images", "enemy_bullet.png")).convert_alpha()
enemy_bullet_image = pygame.transform.scale(enemy_bullet_image, (20, 40))

background_image = pygame.image.load(os.path.join(BASE_DIR, "images", "background.png")).convert()
background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))

# Stars
stars = []

for i in range(60):

    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)

    stars.append([x, y])


# Reset Game
def reset_game():

    global player, bullets, enemy_bullets
    global enemies, enemy_health, score, health
    global enemy_timer, fire_timer
    global player_fire_timer, game_over

    player = pygame.Rect(375, 500, 50, 50)

    bullets = []
    enemy_bullets = []
    enemies = []

    enemy_health = {}

    score = 0
    health = 100

    enemy_timer = 0
    fire_timer = 0
    player_fire_timer = 0

    game_over = False


reset_game()

# Player Speed
player_speed = 5

# Game Running
running = True

while running:

    clock.tick(60)

    # Background
    screen.blit(background_image, (0, 0))

    # Background Stars
    for star in stars:

        pygame.draw.circle(
            screen,
            WHITE,
            (star[0], star[1]),
            2
        )

        star[1] += 2

        if star[1] > HEIGHT:

            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r and game_over:

                reset_game()

    # Game Logic
    if not game_over:

        keys = pygame.key.get_pressed()

        # Player Movement
        if keys[pygame.K_LEFT] and player.left > 0:
            player.x -= player_speed

        if keys[pygame.K_RIGHT] and player.right < WIDTH:
            player.x += player_speed

        if keys[pygame.K_UP] and player.top > 0:
            player.y -= player_speed

        if keys[pygame.K_DOWN] and player.bottom < HEIGHT:
            player.y += player_speed

        # Automatic Player Shooting
        player_fire_timer += 1

        if player_fire_timer >= 3:

            bullet = pygame.Rect(
                player.centerx - 5,
                player.top,
                10,
                20
            )

            bullets.append(bullet)

            player_fire_timer = 0

        # Create Enemies
        enemy_timer += 1

        if enemy_timer > max(60, 80 - score // 100):

            x = random.randint(0, WIDTH - 25)

            enemy = pygame.Rect(x, 0, 25, 25)

            enemies.append(enemy)

            # Give Enemy 2 Lives
            enemy_health[id(enemy)] = 2

            enemy_timer = 0

        # Enemy Shooting
        fire_timer += 1

        if fire_timer > 60 and enemies:

            enemy = random.choice(enemies)

            bullet = pygame.Rect(
                enemy.centerx - 5,
                enemy.bottom,
                10,
                20
            )

            enemy_bullets.append(bullet)

            fire_timer = 0

        # Move Player Bullets
        for bullet in bullets:

            bullet.y -= 15

        bullets = [
            b for b in bullets if b.bottom > 0
        ]

        # Move Enemy Bullets
        for bullet in enemy_bullets:

            bullet.y += 5

        enemy_bullets = [
            b for b in enemy_bullets if b.top < HEIGHT
        ]

        # Player Bullets Destroy Enemy Bullets
        for bullet in bullets[:]:

            for enemy_bullet in enemy_bullets[:]:

                if bullet.colliderect(enemy_bullet):

                    bullets.remove(bullet)
                    enemy_bullets.remove(enemy_bullet)

                    break

        # Move Enemies
        for enemy in enemies:

            enemy.y += 3

        # Player Bullets Hit Enemies
        for bullet in bullets[:]:

            for enemy in enemies[:]:

                if bullet.colliderect(enemy):

                    bullets.remove(bullet)

                    # Reduce Enemy Life
                    enemy_health[id(enemy)] -= 1

                    # Enemy Dies After 2 Hits
                    if enemy_health[id(enemy)] <= 0:

                        enemies.remove(enemy)

                        del enemy_health[id(enemy)]

                        score += 10

                        # Increase Player Health by 10
                        health = min(100, health + 10)

                    break

        # Enemy Bullets Hit Player
        for bullet in enemy_bullets[:]:

            if bullet.colliderect(player):

                enemy_bullets.remove(bullet)

                health -= 20

        # Enemies Hit Player or Escape
        for enemy in enemies[:]:

            if enemy.colliderect(player):

                enemies.remove(enemy)

                del enemy_health[id(enemy)]

                health -= 20

            elif enemy.top > HEIGHT:

                enemies.remove(enemy)

                del enemy_health[id(enemy)]

                health -= 10

        # Game Over
        if health <= 0:

            health = 0
            game_over = True
            
    # Draw Player
    if not game_over:

        screen.blit(player_image, player)

    # Draw Player Bullets
    for bullet in bullets:

        screen.blit(
            player_bullet_image,
            bullet
        )

    # Draw Enemy Bullets
    for bullet in enemy_bullets:

        screen.blit(
            enemy_bullet_image,
            bullet
        )

    # Draw Enemies and Enemy Life
    for enemy in enemies:

        # Draw Enemy
        screen.blit(enemy_image, enemy)

        # Enemy Life Bar Background
        pygame.draw.rect(
            screen,
            WHITE,
            (enemy.x, enemy.y - 15, 25, 5)
        )

        # Enemy Current Life Bar
        pygame.draw.rect(
            screen,
            GREEN,
            (
                enemy.x,
                enemy.y - 15,
                enemy_health[id(enemy)] * 12,
                5
            )
        )

        # Show Enemy Life Number
        enemy_life_text = font.render(
            "HP: " + str(enemy_health[id(enemy)]),
            True,
            WHITE
        )

        screen.blit(
            enemy_life_text,
            (enemy.x - 5, enemy.y - 45)
        )

    # Score
    score_text = font.render(
        "Score: " + str(score),
        True,
        WHITE
    )

    # Player Health
    health_text = font.render(
        "Health: " + str(health),
        True,
        WHITE
    )

    screen.blit(score_text, (10, 10))
    screen.blit(health_text, (10, 45))

    # Game Over Screen
    if game_over:

        game_text = big_font.render(
            "GAME OVER",
            True,
            RED
        )

        restart_text = font.render(
            "Press R to Restart",
            True,
            WHITE
        )

        screen.blit(
            game_text,
            (WIDTH // 2 - 160, HEIGHT // 2 - 50)
        )

    
        screen.blit(
            restart_text,
            (WIDTH // 2 - 120, HEIGHT // 2 + 20)
        )

    pygame.display.update()

pygame.quit()
