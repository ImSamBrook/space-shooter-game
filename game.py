import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Shooter - Dodge & Shoot!")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)

# Clock for FPS
clock = pygame.time.Clock()
FPS = 60

# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 50))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = 5
        self.health = 100
        self.bullets = pygame.sprite.Group()
        
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_SPACE]:
            self.shoot()
            
    def shoot(self):
        if len(self.bullets) < 5:  # Max 5 bullets
            bullet = Bullet(self.rect.centerx, self.rect.top)
            self.bullets.add(bullet)
            all_sprites.add(bullet)
            
    def draw(self, surface):
        surface.blit(self.image, self.rect)
        self.bullets.draw(surface)

# Bullet class
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((5, 15))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 7
        
    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()

# Enemy class
class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speed = random.randint(2, 5)
        self.horizontal_speed = random.randint(-2, 2)
        
    def update(self):
        self.rect.y += self.speed
        self.rect.x += self.horizontal_speed
        
        # Bounce off walls
        if self.rect.left < 0 or self.rect.right > SCREEN_WIDTH:
            self.horizontal_speed *= -1
            
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# Power-up class
class PowerUp(pygame.sprite.Sprite):
    def __init__(self, x, y, power_type):
        super().__init__()
        self.power_type = power_type
        if power_type == "health":
            self.image = pygame.Surface((20, 20))
            self.image.fill(GREEN)
        else:  # "shield"
            self.image = pygame.Surface((20, 20))
            self.image.fill(CYAN)
        self.rect = self.image.get_rect()
        self.rect.center = (x, y)
        self.speed = 2
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# Sprite groups
all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
powerups = pygame.sprite.Group()

# Create player
player = Player()
all_sprites.add(player)

# Game variables
score = 0
wave = 1
spawn_timer = 0
enemy_count = 5
shield_active = False
shield_timer = 0

# Game loop
running = True
while running:
    clock.tick(FPS)
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Update
    player.update()
    all_sprites.update()
    player.bullets.update()
    
    # Spawn enemies
    spawn_timer += 1
    if spawn_timer > 30 and len(enemies) < enemy_count:
        enemy = Enemy()
        enemies.add(enemy)
        all_sprites.add(enemy)
        spawn_timer = 0
    
    # Check bullet-enemy collisions
    for bullet in player.bullets:
        hits = pygame.sprite.spritecollide(bullet, enemies, True)
        if hits:
            score += 10 * len(hits)
            bullet.kill()
            # Random power-up drop
            if random.random() < 0.2:
                powerup = PowerUp(bullet.rect.centerx, bullet.rect.centery, 
                                 random.choice(["health", "shield"]))
                powerups.add(powerup)
                all_sprites.add(powerup)
    
    # Check player-enemy collisions
    hits = pygame.sprite.spritecollide(player, enemies, True)
    if hits:
        if shield_active:
            shield_active = False
        else:
            player.health -= 20
        
        if player.health <= 0:
            running = False
    
    # Check player-powerup collisions
    powerup_hits = pygame.sprite.spritecollide(player, powerups, True)
    for powerup in powerup_hits:
        if powerup.power_type == "health":
            player.health = min(100, player.health + 30)
        else:  # shield
            shield_active = True
            shield_timer = 300  # 5 seconds at 60 FPS
    
    # Shield timer
    if shield_active:
        shield_timer -= 1
        if shield_timer <= 0:
            shield_active = False
    
    # Increase difficulty
    if score > 0 and score % 200 == 0:
        wave += 1
        enemy_count = min(15, 5 + wave)
    
    # Drawing
    screen.fill(BLACK)
    all_sprites.draw(screen)
    player.draw(screen)
    powerups.draw(screen)
    
    # Draw shield indicator
    if shield_active:
        pygame.draw.circle(screen, CYAN, player.rect.center, 60, 2)
    
    # Draw UI
    font = pygame.font.Font(None, 36)
    score_text = font.render(f"Score: {score}", True, WHITE)
    health_text = font.render(f"Health: {player.health}", True, WHITE if not shield_active else CYAN)
    wave_text = font.render(f"Wave: {wave}", True, WHITE)
    
    screen.blit(score_text, (10, 10))
    screen.blit(health_text, (SCREEN_WIDTH - 250, 10))
    screen.blit(wave_text, (SCREEN_WIDTH // 2 - 80, 10))
    
    # Draw game over screen
    if player.health <= 0:
        game_over_font = pygame.font.Font(None, 72)
        game_over_text = game_over_font.render("GAME OVER", True, RED)
        final_score_text = font.render(f"Final Score: {score}", True, WHITE)
        restart_text = font.render("Press ESC to exit", True, WHITE)
        
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT // 2 - 100))
        screen.blit(final_score_text, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 100))
    
    pygame.display.flip()

pygame.quit()
