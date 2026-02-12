import random
import pygame

import mycpp
import track
from controllers import (
    CarVisual,
    LocalHumanController,
    SimpleAIDriver,
    ComplexAIDriver,
    handle_collisions,
)

SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 600
BORDER_MARGIN = 10

class GameWorld:
    """
    - створення машин, контролерів
    - відлік 3,2,1, GO
    - час гонки
    - кола та чекпоїнти
    - трава (сповільнює)
    - колізії
    """

    def __init__(self, mode, ai_type):
        self.mode = mode
        self.ai_type = ai_type

        self.cars = []
        self.visuals = []
        # ВИПРАВЛЕННЯ 1: Перейменовано controllers -> drivers для сумісності з main.py
        self.drivers = [] 

        self.time = 0.0
        self.max_time = 120.0
        self.finished = False
        self.winner_index = None

        self.num_laps_to_win = 2
        self.laps = []
        self.checkpoints_positions = [ # 4 чекпоїнти на трасі (по кутах)
            track.TRACK_POINTS[2],  # верхній правий
            track.TRACK_POINTS[3],  # правий нижче
            track.TRACK_POINTS[5],  # нижній лівий
            track.TRACK_POINTS[7],  # лівий верхній
        ]
        self.checkpoint_radius = 40.0
        self.checkpoints_hit = []

        self.started = False
        self.countdown = 3.0
        self.go_timer = 0.0


    def create_car_by_type(self, name, car_type_name):
        if car_type_name == "SportCar":
            return mycpp.SportCar(name, 80.0, 10.0, 100.0)
        elif car_type_name == "FormulaCar":
            return mycpp.FormulaCar(name, 100.0, 12.0, 100.0)
        elif car_type_name == "Truck":
            return mycpp.Truck(name, 40.0, 4.0, 150.0)
        else:
            return mycpp.Car(name, 50.0, 5.0, 100.0)

    def _init_lap_data(self):
        n = len(self.cars)
        self.laps = [0 for _ in range(n)]
        self.checkpoints_hit = [
            [False for _ in self.checkpoints_positions] for _ in range(n)
        ]

    def spawn_human_vs_human(self, class_p1, class_p2):
        base_x = track.START_X + 40
        base_y = track.START_Y + 5

        car1 = self.create_car_by_type("Player1", class_p1)
        car2 = self.create_car_by_type("Player2", class_p2)

        vis1 = CarVisual(car1, base_x, base_y - 15, track.START_ANGLE,
                 (240, 220, 100), "P1", class_p1)
        vis2 = CarVisual(car2, base_x, base_y + 15, track.START_ANGLE,
                 (250, 160, 60), "P2", class_p2)

        self.cars = [car1, car2]
        self.visuals = [vis1, vis2]
        # ВИПРАВЛЕННЯ: додаємо у self.drivers
        self.drivers = [
            LocalHumanController(vis1, pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d),
            LocalHumanController(vis2, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT),
        ]
        self._init_lap_data()

    def spawn_human_vs_ai(self, player_class):
        base_x = track.START_X + 40
        base_y = track.START_Y + 5

        player_car = self.create_car_by_type("Player", player_class)
        ai_classes = ["SportCar", "FormulaCar", "Truck"]
        ai_class1 = random.choice(ai_classes)
        ai_class2 = random.choice(ai_classes)
        ai_car1 = self.create_car_by_type("AI1", ai_class1)
        ai_car2 = self.create_car_by_type("AI2", ai_class2)

        vis_player = CarVisual(player_car, base_x, base_y - 15, track.START_ANGLE,
                        (240, 220, 100), "P", player_class)
        vis_ai1 = CarVisual(ai_car1, base_x - 20, base_y + 5, track.START_ANGLE,
                         (80, 130, 255), "AI1", ai_class1)
        vis_ai2 = CarVisual(ai_car2, base_x - 40, base_y + 25, track.START_ANGLE,
                         (220, 80, 80), "AI2", ai_class2)

        self.cars = [player_car, ai_car1, ai_car2]
        self.visuals = [vis_player, vis_ai1, vis_ai2]

        # ВИПРАВЛЕННЯ: додаємо у self.drivers
        self.drivers = [
            LocalHumanController(vis_player, pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d)
        ]

        if self.ai_type == "simple":
            self.drivers.append(SimpleAIDriver(vis_ai1))
            self.drivers.append(SimpleAIDriver(vis_ai2))
        else:
            self.drivers.append(ComplexAIDriver(vis_ai1))
            self.drivers.append(ComplexAIDriver(vis_ai2))

        self._init_lap_data()


    def update(self, dt, pressed):
        if self.finished:
            return

        if not self.started:
            self.countdown -= dt
            if self.countdown <= 0:
                self.countdown = 0.0
                self.started = True
                self.go_timer = 1.0
            return

        self.time += dt
        if self.time >= self.max_time:
            self.finished = True
            return

        if self.go_timer > 0:
            self.go_timer -= dt
            if self.go_timer < 0:
                self.go_timer = 0

        for vis in self.visuals:
            if vis.collision_cooldown > 0:
                vis.collision_cooldown -= dt
                if vis.collision_cooldown < 0:
                    vis.collision_cooldown = 0

        from controllers import LocalHumanController
        
        # ВИПРАВЛЕННЯ: Ітеруємось по self.drivers
        for driver in self.drivers:
            driver_type = type(driver).__name__
            
            # Якщо це людина АБО наш Гібридний контролер (автопілот)
            # Їм обом потрібні клавіші (pressed), бо Гібрид має ручний режим
            if "Human" in driver_type or "Hybrid" in driver_type:
                driver.update(pressed, dt)
            else:
                # Звичайні боти отримують тільки час
                driver.update(dt)

        for vis in self.visuals:
            if not track.is_on_track(vis.x, vis.y):
                speed = vis.car.get_speed()
                if speed > 5.0:
                    vis.car.brake(dt * 0.6)

        handle_collisions(self.visuals)

        self._update_laps_and_winner()
    
        for vis in self.visuals:
            if vis.x < BORDER_MARGIN:
                vis.x = BORDER_MARGIN
            elif vis.x > SCREEN_WIDTH - BORDER_MARGIN:
                vis.x = SCREEN_WIDTH - BORDER_MARGIN

            if vis.y < BORDER_MARGIN:
                vis.y = BORDER_MARGIN
            elif vis.y > SCREEN_HEIGHT - BORDER_MARGIN:
                vis.y = SCREEN_HEIGHT - BORDER_MARGIN



    def _update_laps_and_winner(self):
        for idx, vis in enumerate(self.visuals):
            for cp_i, (cx, cy) in enumerate(self.checkpoints_positions):
                if not self.checkpoints_hit[idx][cp_i]:
                    if (vis.x - cx) ** 2 + (vis.y - cy) ** 2 <= self.checkpoint_radius**2:
                        self.checkpoints_hit[idx][cp_i] = True


            if (vis.prev_x < track.START_X <= vis.x and
                    abs(vis.y - track.START_Y) < 40):
                if all(self.checkpoints_hit[idx]):
                    self.laps[idx] += 1
                    self.checkpoints_hit[idx] = [False] * len(self.checkpoints_positions)

        for i, lap in enumerate(self.laps):
            if lap >= self.num_laps_to_win and not self.finished:
                self.finished = True
                self.winner_index = i
                break