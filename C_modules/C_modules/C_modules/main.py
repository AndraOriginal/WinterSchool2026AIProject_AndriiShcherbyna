import sys
import pygame
import os
import math
import pickle # Потрібно для завантаження мозку
import neat   # Потрібно для нейромережі

# Імпорти проекту
try:
    import track
    from world import GameWorld
    import agent
    from controllers import LocalHumanController
except ImportError as e:
    print(f"Critical Import Error: {e}")
    sys.exit(1)


WIDTH, HEIGHT = 1024, 600
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racing Game - Курсовий проєкт")
clock = pygame.time.Clock()

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# --- ГЛОБАЛЬНІ ЗМІННІ ДЛЯ ШІ ---
NEAT_CONFIG = None
BEST_GENOME = None

def load_ai_data():
    """Завантажує конфігурацію NEAT та найкращого гонщика."""
    global NEAT_CONFIG, BEST_GENOME
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config-feedforward.txt")
    genome_path = os.path.join(local_dir, "best_racer.pkl")

    # 1. Завантаження конфігу
    if os.path.exists(config_path):
        NEAT_CONFIG = neat.config.Config(neat.DefaultGenome, neat.DefaultReproduction,
                                         neat.DefaultSpeciesSet, neat.DefaultStagnation,
                                         config_path)
    else:
        print("УВАГА: Не знайдено config-feedforward.txt! Автопілот не працюватиме.")
        return

    # 2. Завантаження мозку
    if os.path.exists(genome_path):
        with open(genome_path, "rb") as f:
            BEST_GENOME = pickle.load(f)
        print("AI Brain loaded successfully!")
    else:
        print("УВАГА: Не знайдено best_racer.pkl! Запустіть тренування.")

# Запускаємо завантаження одразу
load_ai_data()


# --- КЛАС ГІБРИДНОГО КОНТРОЛЕРА ---
class HybridController:
    def __init__(self, original_human_controller, net):
        self.original = original_human_controller
        self.visual = original_human_controller.visual
        self.is_autopilot = False
        self.ai_driver = agent.NeuralDriver(self.visual, net)
        print(f"--- HYBRID CREATED for {self.visual.label} ---")

    def toggle_mode(self):
        self.is_autopilot = not self.is_autopilot
        mode = "AUTO" if self.is_autopilot else "MANUAL"
        print(f"[System] Switched {self.visual.label} to {mode}")

    def update(self, *args, **kwargs):
        # Ми перехоплюємо всі аргументи, які гра передає водію
        # Зазвичай це (pressed_keys, dt) або навпаки
        
        # Витягуємо dt (час) з аргументів для ШІ
        dt = 0.016 # дефолт
        for arg in args:
            if isinstance(arg, float):
                dt = arg
                
        if self.is_autopilot:
            # ШІ керує
            self.ai_driver.update(dt)
        else:
            # Людина керує (передаємо всі аргументи як було)
            self.original.update(*args, **kwargs)

    def draw(self, screen):
        if self.is_autopilot:
            self.ai_driver.raycaster.draw(screen)


# --- РЕСУРСИ ТА НАЛАШТУВАННЯ ГРИ ---

CAR_SCALE = 0.10

def load_car_image(filename, scale=CAR_SCALE):
    path = os.path.join(ASSETS_DIR, filename)
    # Заглушка, якщо немає картинки - малюємо квадрат, щоб не крашилось
    if not os.path.exists(path):
        surf = pygame.Surface((400, 200))
        surf.fill((255, 0, 255))
        return surf

    img = pygame.image.load(path).convert_alpha()
    if scale != 1.0:
        w, h = img.get_size()
        img = pygame.transform.smoothscale(
            img, (int(w * scale), int(h * scale))
        )
    return img

CAR_IMAGES_BY_TYPE = {
    "SportCar":   load_car_image("sportcar_orange.png"),
    "FormulaCar": load_car_image("formulacar_black.png"),
    "Truck":      load_car_image("truckcar_green.png"),
    "Base":       load_car_image("sportcar_orange.png"),
}

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (90, 90, 90)
DARK_GRAY = (30, 30, 30)
LIGHT_GRAY = (160, 160, 160)
BLUE = (80, 130, 255)
GREEN = (80, 200, 120)
RED = (220, 80, 80)

FONT_BIG = pygame.font.SysFont("arial", 40)
FONT_MED = pygame.font.SysFont("arial", 26)
FONT_SMALL = pygame.font.SysFont("arial", 20)

class Button:
    def __init__(self, text, x, y, width, height, callback,
                 bg_color=GRAY, hover_color=BLUE, text_color=WHITE):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.callback = callback
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface):
        color = self.hover_color if self.hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, BLACK, self.rect, width=2, border_radius=10)

        surf = FONT_MED.render(self.text, True, self.text_color)
        rect = surf.get_rect(center=self.rect.center)
        surface.blit(surf, rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                self.callback()


class GameState:
    MAIN_MENU = "MAIN_MENU"
    MODE_SELECT = "MODE_SELECT"
    AI_SELECT = "AI_SELECT"
    GAME = "GAME"


class GamePhase:
    CAR_SELECT = "CAR_SELECT"
    RACING = "RACING"


class GameConfig:
    def __init__(self):
        self.mode = None       
        self.ai_type = None    


current_state = GameState.MAIN_MENU
game_phase = None
config = GameConfig()
buttons = []
world: GameWorld | None = None

car_selection_player = None
selected_class_p1 = None
selected_class_p2 = None


def set_state(new_state):
    global current_state, game_phase, world
    current_state = new_state

    if new_state == GameState.MAIN_MENU:
        build_main_menu()
    elif new_state == GameState.MODE_SELECT:
        build_mode_select_menu()
    elif new_state == GameState.AI_SELECT:
        build_ai_select_menu()
    elif new_state == GameState.GAME:
        world = GameWorld(config.mode, config.ai_type)
        start_car_selection()


def build_main_menu():
    global buttons
    buttons = []
    w, h = 300, 70
    x = (WIDTH - w) // 2
    y = HEIGHT // 2 - h // 2

    def on_play():
        set_state(GameState.MODE_SELECT)

    buttons.append(Button("Грати →", x, y, w, h, on_play))


def build_mode_select_menu():
    global buttons
    buttons = []
    w, h = 440, 60
    start_y = HEIGHT // 2 - h - 20
    x = (WIDTH - w) // 2

    def on_hh():
        config.mode = "human_vs_human"
        config.ai_type = None
        set_state(GameState.GAME)

    def on_vs_ai():
        config.mode = "human_vs_ai"
        set_state(GameState.AI_SELECT)

    def on_back():
        set_state(GameState.MAIN_MENU)

    buttons.append(Button("Грати з гравцем (проти людини)",
                          x, start_y, w, h, on_hh))
    buttons.append(Button("Грати з штучним інтелектом",
                          x, start_y + h + 20, w, h, on_vs_ai,
                          bg_color=GREEN, hover_color=(60, 180, 100)))
    buttons.append(Button("Назад",
                          x, start_y + 2 * (h + 20), w, h, on_back,
                          bg_color=RED, hover_color=(200, 50, 50)))


def build_ai_select_menu():
    global buttons
    buttons = []
    w, h = 380, 60
    start_y = HEIGHT // 2 - h - 20
    x = (WIDTH - w) // 2

    def on_simple():
        config.ai_type = "simple"
        set_state(GameState.GAME)

    def on_complex():
        config.ai_type = "complex"
        set_state(GameState.GAME)

    def on_back():
        set_state(GameState.MODE_SELECT)

    buttons.append(Button("Простий алгоритм",
                          x, start_y, w, h, on_simple))
    buttons.append(Button("Складний алгоритм",
                          x, start_y + h + 20, w, h, on_complex))
    buttons.append(Button("Назад",
                          x, start_y + 2 * (h + 20), w, h, on_back,
                          bg_color=RED, hover_color=(200, 50, 50)))


def start_car_selection():
    global game_phase, car_selection_player, selected_class_p1, selected_class_p2
    game_phase = GamePhase.CAR_SELECT
    selected_class_p1 = None
    selected_class_p2 = None
    car_selection_player = 1
    build_car_select_menu()


def build_car_select_menu():
    global buttons
    buttons = []
    w, h = 220, 60
    spacing = 20
    total_w = 3 * w + 2 * spacing
    start_x = (WIDTH - total_w) // 2
    y = HEIGHT // 2

    def make_cb(name):
        def cb():
            on_car_class_selected(name)
        return cb

    buttons.append(Button("SportCar", start_x, y, w, h,
                          make_cb("SportCar"),
                          bg_color=(250, 160, 60), hover_color=(240, 220, 100)))
    buttons.append(Button("FormulaCar", start_x + (w + spacing), y, w, h,
                          make_cb("FormulaCar"),
                          bg_color=BLUE, hover_color=(120, 170, 255)))
    buttons.append(Button("Truck", start_x + 2 * (w + spacing), y, w, h,
                          make_cb("Truck"),
                          bg_color=GREEN, hover_color=(60, 180, 100)))

    def on_back():
        set_state(GameState.MAIN_MENU)

    buttons.append(Button("Вийти в меню", WIDTH - 220, HEIGHT - 70, 200, 50,
                          on_back, bg_color=RED, hover_color=(200, 50, 50)))


def inject_autopilot():
    print("\n--- DEBUG: СПРОБА ЗАПУСКУ АВТОПІЛОТА ---")
    
    if NEAT_CONFIG is None or BEST_GENOME is None:
        print("--- POMYLKA: Немає файлів мозку (config або pkl) ---")
        return

    # Створюємо мережу
    net = neat.nn.FeedForwardNetwork.create(BEST_GENOME, NEAT_CONFIG)

    # Перевіряємо, чи є водії
    if not hasattr(world, 'drivers'):
        print("--- POMYLKA: У об'єкті world немає списку drivers ---")
        return

    print(f"--- DEBUG: Знайдено {len(world.drivers)} водіїв ---")

    # Проходимо по списку і шукаємо людину
    # Ми замінюємо ПЕРШОГО-ЛІПШОГО водія, який схожий на людину
    injected = False
    for i, driver in enumerate(world.drivers):
        driver_type = type(driver).__name__
        print(f"   Driver [{i}]: {driver_type}")
        
        # Перевіряємо по назві, щоб уникнути помилок імпорту
        if "Human" in driver_type or "Local" in driver_type:
            print(f"   >>> ІН'ЄКЦІЯ АВТОПІЛОТА в Driver [{i}] <<<")
            world.drivers[i] = HybridController(driver, net)
            injected = True
    
    if not injected:
        print("--- WARNING: Не знайдено Human контролера для заміни! ---")
    print("------------------------------------------\n")


def on_car_class_selected(car_type_name):
    global car_selection_player, selected_class_p1, selected_class_p2, game_phase, world

    if config.mode == "human_vs_human":
        if car_selection_player == 1:
            selected_class_p1 = car_type_name
            car_selection_player = 2
            build_car_select_menu()
        else:
            selected_class_p2 = car_type_name
            world.spawn_human_vs_human(selected_class_p1, selected_class_p2)
            
            # !!! ТУТ ВМИКАЄМО ПІДТРИМКУ АВТОПІЛОТА !!!
            inject_autopilot()

            game_phase = GamePhase.RACING
            build_game_buttons()
    else:
        selected_class_p1 = car_type_name
        world.spawn_human_vs_ai(selected_class_p1)
        
        # !!! ТУТ ВМИКАЄМО ПІДТРИМКУ АВТОПІЛОТА !!!
        inject_autopilot()

        game_phase = GamePhase.RACING
        build_game_buttons()


def build_game_buttons():
    global buttons
    buttons = []

    def on_back():
        config.mode = None
        config.ai_type = None
        set_state(GameState.MAIN_MENU)

    buttons.append(Button("Вийти в меню", WIDTH - 220, HEIGHT - 70, 200, 50,
                          on_back, bg_color=RED, hover_color=(200, 50, 50)))


def draw_main_menu():
    screen.fill(DARK_GRAY)
    title = FONT_BIG.render("RACING GAME - Курсовий проєкт", True, WHITE)
    rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 3))
    screen.blit(title, rect)

    sub = FONT_SMALL.render("Натисніть 'Грати', щоб обрати режим", True, LIGHT_GRAY)
    srect = sub.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 40))
    screen.blit(sub, srect)


def draw_mode_select_menu():
    screen.fill(DARK_GRAY)
    title = FONT_BIG.render("Вибір режиму гри", True, WHITE)
    rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 3))
    screen.blit(title, rect)


def draw_ai_select_menu():
    screen.fill(DARK_GRAY)
    title = FONT_BIG.render("Вибір режиму ШІ", True, WHITE)
    rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 3))
    screen.blit(title, rect)

    info = FONT_SMALL.render("Оберіть алгоритм керування суперниками", True, LIGHT_GRAY)
    irect = info.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 40))
    screen.blit(info, irect)


def draw_car_select_screen():
    screen.fill(DARK_GRAY)
    if config.mode == "human_vs_human":
        text = f"Оберіть клас машини для гравця {car_selection_player}"
    else:
        text = "Оберіть клас машини для гравця"
    title = FONT_BIG.render(text, True, WHITE)
    rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 3))
    screen.blit(title, rect)


def draw_debug_markers(world):
    x = int(track.START_X)
    y = int(track.START_Y)
    half = int(getattr(track, "START_LINE_HALF", 60))

    pygame.draw.line(screen, (255, 255, 0), (x, y - half), (x, y + half), 6)
    label = FONT_SMALL.render("START/FINISH", True, (255, 255, 0))
    screen.blit(label, (x + 8, y - half - 18))

    for i, (cx, cy) in enumerate(world.checkpoints_positions):
        cx_i, cy_i = int(cx), int(cy)
        pygame.draw.circle(screen, (0, 200, 255), (cx_i, cy_i), int(world.checkpoint_radius), 2)
        pygame.draw.circle(screen, (0, 200, 255), (cx_i, cy_i), 4)
        cp_label = FONT_SMALL.render(f"CP{i+1}", True, (0, 200, 255))
        screen.blit(cp_label, (cx_i + 8, cy_i - 10))


def draw_game_screen():
    track.draw_track(screen)
    draw_debug_markers(world)
    if world is None:
        return
    
    # --- МАЛЮВАННЯ ЕФЕКТІВ АВТОПІЛОТА ---
    # Перевіряємо, чи є у нас гібридні контролери і малюємо їх "думки"
    if hasattr(world, 'drivers'):
        for driver in world.drivers:
            if isinstance(driver, HybridController):
                driver.draw(screen)

    mode_text = f"Режим: {config.mode}"
    ai_text = f"ШІ: {config.ai_type}" if config.mode == "human_vs_ai" else "ШІ: немає"
    time_text = f"Час гонки: {world.time:5.1f} c"

    mode_surf = FONT_SMALL.render(mode_text, True, WHITE)
    ai_surf = FONT_SMALL.render(ai_text, True, WHITE)
    time_surf = FONT_SMALL.render(time_text, True, WHITE)

    screen.blit(mode_surf, (20, 20))
    screen.blit(ai_surf, (20, 45))
    screen.blit(time_surf, (20, 70))
    
    # Підказка про кнопку P
    if NEAT_CONFIG is not None:
        help_p = FONT_SMALL.render("[P] - Autopilot ON/OFF", True, (0, 255, 255))
        screen.blit(help_p, (20, HEIGHT - 100))

    stats_y = 110
    for idx, vis in enumerate(world.visuals):
        car_type = getattr(vis, "car_type", "Base")
        base_img = CAR_IMAGES_BY_TYPE.get(car_type, CAR_IMAGES_BY_TYPE["Base"])

        angle_deg = -math.degrees(vis.angle)
        rotated = pygame.transform.rotate(base_img, angle_deg)

        rect = rotated.get_rect(center=(int(vis.x), int(vis.y)))
        screen.blit(rotated, rect)

        # Перевірка на автопілот для кольору підпису
        label_color = BLACK
        # Спробуємо знайти контролер для цієї візуалки
        if hasattr(world, 'drivers') and idx < len(world.drivers):
            driver = world.drivers[idx]
            if isinstance(driver, HybridController) and driver.is_autopilot:
                label_color = (0, 255, 255) # Cyan для автопілота
                
                # Додатковий маркер над машиною
                auto_label = FONT_SMALL.render("AUTO", True, (0, 255, 255))
                screen.blit(auto_label, (vis.x - 20, vis.y - 45))

        label = FONT_SMALL.render(vis.label, True, label_color)
        lrect = label.get_rect(center=(int(vis.x), int(vis.y) - 25))
        screen.blit(label, lrect)

        speed = vis.car.get_speed()
        fuel  = vis.car.get_fuel()
        lap = world.laps[idx] if idx < len(world.laps) else 0

        text = f"{vis.label}: v={speed:5.1f}  fuel={fuel:6.1f}  коло={lap}/{world.num_laps_to_win}"
        stat_surf = FONT_SMALL.render(text, True, WHITE)
        screen.blit(stat_surf, (20, stats_y))
        stats_y += 22


    if not world.started and world.countdown > 0:
        n = int(world.countdown) + 1
        txt = FONT_BIG.render(str(n), True, WHITE)
        rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(txt, rect)
    elif world.go_timer > 0:
        txt = FONT_BIG.render("GO!", True, WHITE)
        rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(txt, rect)

    if world.finished:
        msg = "ФІНІШ!"
        if world.winner_index is not None and world.winner_index < len(world.visuals):
            winner_label = world.visuals[world.winner_index].label
            msg = f"ФІНІШ! Переміг {winner_label}"
        txt = FONT_BIG.render(msg, True, WHITE)
        rect = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
        screen.blit(txt, rect)


def main_loop():
    set_state(GameState.MAIN_MENU)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        pressed = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                # Вихід в меню
                if event.key == pygame.K_ESCAPE:
                    if current_state == GameState.GAME and game_phase == GamePhase.RACING:
                        set_state(GameState.MAIN_MENU)
                    else:
                        running = False
                
                # --- УВІМКНЕННЯ АВТОПІЛОТА КНОПКОЮ P ---
                if event.key == pygame.K_p and current_state == GameState.GAME:
                    print("[Input] Натиснуто P") # DEBUG: Перевірка натискання
                    if world and hasattr(world, 'drivers'):
                        for driver in world.drivers:
                            # ВИПРАВЛЕННЯ: Перевіряємо назву класу рядком, 
                            # щоб уникнути помилок з типами (isinstance)
                            if type(driver).__name__ == "HybridController":
                                driver.toggle_mode()
                            else:
                                # DEBUG: Показує, які драйвери є, якщо P не працює
                                # print(f"Ignored driver type: {type(driver).__name__}") 
                                pass

            for btn in buttons:
                btn.handle_event(event)

        for btn in buttons:
            btn.update(mouse_pos)

        if current_state == GameState.GAME and game_phase == GamePhase.RACING and world is not None:
            world.update(dt, pressed)

        if current_state == GameState.MAIN_MENU:
            draw_main_menu()
        elif current_state == GameState.MODE_SELECT:
            draw_mode_select_menu()
        elif current_state == GameState.AI_SELECT:
            draw_ai_select_menu()
        elif current_state == GameState.GAME:
            if game_phase == GamePhase.CAR_SELECT:
                draw_car_select_screen()
            else:
                draw_game_screen()

        for btn in buttons:
            btn.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main_loop()