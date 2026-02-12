import pygame
import os
import math
import sys
import pickle
import neat

# Імпортуємо модулі проекту
try:
    import mycpp
    import track
    import world
    import agent
    from controllers import CarVisual
except ImportError as e:
    print("Помилка імпорту модулів гри. Переконайтеся, що файл знаходиться в папці з проектом.")
    print(e)
    sys.exit()

# Налаштування екрану
WIDTH, HEIGHT = 1200, 800
FPS = 60  # Спробуйте 60, щоб бачити рух. Якщо хочете моментально - ставте 0.

def eval_genomes(genomes, config):
    """
    Ця функція запускається для кожного покоління.
    """
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("NEAT Training - Generation Learning")
    clock = pygame.time.Clock()

    # Списки для зберігання об'єктів цього покоління
    nets = []       # Нейромережі
    ge = []         # Геноми (для запису фітнесу)
    drivers = []    # Наші NeuralDriver
    
    # [Індекс_наступної_точки, Кількість_кіл] для кожного водія
    drivers_progress = [] 

    # Створюємо машини для кожного геному
    for genome_id, genome in genomes:
        # 1. Створюємо мережу
        net = neat.nn.FeedForwardNetwork.create(genome, config)
        nets.append(net)
        
        # 2. Початковий фітнес = 0
        genome.fitness = 0
        ge.append(genome)
        
        # 3. Створюємо C++ авто
        c_car = mycpp.SportCar("AI_Sport", 120.0, 15.0, 110.0)
        
        # 4. Створюємо візуальну частину
        start_x, start_y = track.TRACK_POINTS[0]
        visual = CarVisual(c_car, start_x, start_y, 0.0, (255, 0, 0), "AI")
        
        # 5. Створюємо драйвера
        driver = agent.NeuralDriver(visual, net)
        drivers.append(driver)
        
        # 6. Додаємо запис про прогрес (починаємо з 0 точки і 0 кіл)
        drivers_progress.append([0, 0])

    # --- ГОЛОВНИЙ ЦИКЛ ПОКОЛІННЯ ---
    run = True
    while run and len(drivers) > 0:
        dt = clock.tick(FPS) / 1000.0
        
        # Обробка виходу
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Оновлення всіх машин
        # Йдемо у зворотному порядку для безпечного видалення
        for i in range(len(drivers) - 1, -1, -1):
            driver = drivers[i]
            genome = ge[i]
            
            # --- 1. Логіка руху ---
            driver.update(dt)
            
            # --- 2. Отримання швидкості ---
            # Виправляємо потенційну помилку доступу: беремо car через visual
            speed = driver.visual.car.get_speed()
            
            # --- 3. Базова система винагород ---
            # Нагорода за рух (чим швидше, тим краще)
            genome.fitness += speed * 0.1
            
            # Покарання за простій (якщо стоїть на місці)
            if speed < 1.0 and driver.time_alive > 2.0:
                 genome.fitness -= 10
                 ge.pop(i)
                 nets.pop(i)
                 drivers.pop(i)
                 drivers_progress.pop(i)
                 continue

            # --- 4. Перевірка на смерть (Виїзд на траву) ---
            if not track.is_on_track(driver.visual.x, driver.visual.y):
                genome.fitness -= 50 # Штраф
                ge.pop(i)
                nets.pop(i)
                drivers.pop(i)
                drivers_progress.pop(i)
                continue

            # --- 5. НОВА ЛОГІКА: ЧЕКПОІНТИ ТА КОЛА ---
            
            # Отримуємо індекс наступної точки, куди має їхати цей агент
            next_pt_idx = drivers_progress[i][0]
            target_pt = track.TRACK_POINTS[next_pt_idx]
            
            # Рахуємо дистанцію до цієї точки
            dist = math.hypot(driver.visual.x - target_pt[0], driver.visual.y - target_pt[1])
            
            # Якщо під'їхав достатньо близько (радіус 150 пікселів)
            if dist < 150:
                drivers_progress[i][0] += 1  # Зараховуємо точку, переходимо до наступної
                genome.fitness += 50       # Бонус за правильний напрямок
                
                # Перевірка: чи пройшов він всі точки траси (завершив коло)?
                if drivers_progress[i][0] >= len(track.TRACK_POINTS):
                    drivers_progress[i][0] = 0  # Скидаємо індекс на початок
                    drivers_progress[i][1] += 1 # +1 Коло
                    genome.fitness += 1000      # Великий бонус за коло
                    print(f"Агент {i} проїхав {drivers_progress[i][1]} коло!")

            # --- 6. УМОВА ПЕРЕМОГИ (2 КОЛА) ---
            if drivers_progress[i][1] >= 2:
                print(f"!!! Агент {i} ПРОЙШОВ 2 КОЛА! ПЕРЕМОГА !!!")
                genome.fitness += 10000 # Даємо величезний фітнес, щоб він точно став батьком
                
                # Зберігаємо його як переможця одразу (про всяк випадок)
                with open("best_racer.pkl", "wb") as f:
                    pickle.dump(genome, f)
                
                # Завершуємо це покоління достроково, бо ідеал знайдено
                run = False 
                break 

        # --- МАЛЮВАННЯ ---
        screen.fill((30, 100, 30)) # Трава
        
        # Малюємо трасу
        if hasattr(track, 'draw_track'):
             track.draw_track(screen)
        else:
             if len(track.TRACK_POINTS) > 1:
                 pygame.draw.lines(screen, (100, 100, 100), True, track.TRACK_POINTS, 40)

        # Малюємо машини
        for driver in drivers:
            pygame.draw.circle(screen, (0, 0, 255), (int(driver.visual.x), int(driver.visual.y)), 10)
            # Лінії сенсорів
            driver.raycaster.draw(screen)

        # Інфо
        font = pygame.font.SysFont("Arial", 20)
        text = font.render(f"Alive: {len(drivers)} | Gen: {len(drivers_progress)}", True, (255, 255, 255))
        screen.blit(text, (10, 10))

        pygame.display.flip()

def run_neat(config_path):
    # Завантаження конфігурації
    config = neat.config.Config(neat.DefaultGenome, neat.DefaultReproduction,
                                neat.DefaultSpeciesSet, neat.DefaultStagnation,
                                config_path)

    # Створення популяції
    p = neat.Population(config)

    # Вивід статистики
    p.add_reporter(neat.StdOutReporter(True))
    stats = neat.StatisticsReporter()
    p.add_reporter(stats)

    # ЗАПУСК (50 поколінь)
    winner = p.run(eval_genomes, 5)

    print('\nНайкращий геном:\n{!s}'.format(winner))
    
    with open("best_racer.pkl", "wb") as f:
        pickle.dump(winner, f)
        print("Файл 'best_racer.pkl' успішно збережено!")

if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config-feedforward.txt")
    run_neat(config_path)