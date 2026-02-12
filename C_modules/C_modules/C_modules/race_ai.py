import pygame
import sys
import os
import math
import pickle
import neat

# --- ІМПОРТИ ---
try:
    import mycpp
    import track
    import agent
    # Важливо: імпортуємо LocalHumanController для гравця
    from controllers import CarVisual, LocalHumanController
except ImportError as e:
    print(f"ПОМИЛКА ІМПОРТУ: {e}")
    sys.exit()

# --- НАЛАШТУВАННЯ ---
WIDTH, HEIGHT = 1200, 800
FPS = 60

def run_race():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("FINAL BATTLE: Human vs AI Champion")
    clock = pygame.time.Clock()

    # 1. ЗАВАНТАЖЕННЯ КОНФІГУРАЦІЇ NEAT
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config-feedforward.txt")
    
    config = neat.config.Config(neat.DefaultGenome, neat.DefaultReproduction,
                                neat.DefaultSpeciesSet, neat.DefaultStagnation,
                                config_path)

    # 2. ЗАВАНТАЖЕННЯ ПЕРЕМОЖЦЯ
    print("Завантаження мозку AI...")
    if not os.path.exists("best_racer.pkl"):
        print("Помилка: Файл 'best_racer.pkl' не знайдено! Спочатку запустіть train.py.")
        return

    with open("best_racer.pkl", "rb") as f:
        winner_genome = pickle.load(f)

    # Створюємо нейромережу з геному
    net = neat.nn.FeedForwardNetwork.create(winner_genome, config)

    # 3. СТВОРЕННЯ МАШИН
    start_x, start_y = track.TRACK_POINTS[0]

    # --- ГРАВЕЦЬ (Синя) ---
    # Start_x - 40 (лівіше)
    player_car = mycpp.SportCar("Player", 120.0, 15.0, 110.0) 
    player_visual = CarVisual(player_car, start_x - 40, start_y, 0.0, (0, 0, 255), "YOU")
    
    # Контролер (WASD)
    player_controller = LocalHumanController(
        player_visual, 
        pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d
    )

    # --- БОТ (Червона) ---
    # Start_x + 40 (правіше)
    bot_car = mycpp.SportCar("AI_King", 120.0, 15.0, 110.0)
    bot_visual = CarVisual(bot_car, start_x + 40, start_y, 0.0, (255, 0, 0), "BOT")
    
    # Драйвер бота
    bot_driver = agent.NeuralDriver(bot_visual, net)

    # --- ГОЛОВНИЙ ЦИКЛ ---
    run = True
    font = pygame.font.SysFont("Arial", 24)

    while run:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        # --- ОНОВЛЕННЯ ---
        
        # 1. Гравець
        pressed = pygame.key.get_pressed()
        player_controller.update(pressed, dt)
        
        # 2. Бот (думає і їде сам)
        bot_driver.update(dt)

        # --- МАЛЮВАННЯ ---
        screen.fill((30, 100, 30)) # Трава

        # Траса
        if hasattr(track, 'draw_track'):
             track.draw_track(screen)
        else:
             if len(track.TRACK_POINTS) > 1:
                 pygame.draw.lines(screen, (100, 100, 100), True, track.TRACK_POINTS, 40)

        # Функція малювання авто
        def draw_entity(visual, label):
            # Тіло
            rect = pygame.Surface((40, 20), pygame.SRCALPHA)
            pygame.draw.rect(rect, visual.color, (0, 0, 40, 20))
            # Фари
            pygame.draw.rect(rect, (255, 255, 0), (32, 2, 6, 4))
            pygame.draw.rect(rect, (255, 255, 0), (32, 14, 6, 4))
            
            rotated = pygame.transform.rotate(rect, -math.degrees(visual.angle))
            screen.blit(rotated, rotated.get_rect(center=(visual.x, visual.y)))
            
            # Підпис
            lbl = font.render(label, True, (255, 255, 255))
            screen.blit(lbl, (visual.x - 10, visual.y - 30))

        # Малюємо
        draw_entity(player_visual, "YOU")
        draw_entity(bot_visual, "AI")

        # Лінії сенсорів бота (щоб бачити, куди він дивиться)
        bot_driver.raycaster.draw(screen)

        # Інтерфейс швидкості
        p_speed = int(player_car.get_speed())
        b_speed = int(bot_car.get_speed())
        
        ui_text = font.render(f"YOU: {p_speed} km/h   |   AI: {b_speed} km/h", True, (255, 255, 255))
        screen.blit(ui_text, (20, 20))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    run_race()