import math
import pygame
import track  # Імпортуємо модуль траси, щоб перевіряти межі (is_on_track)

# Налаштування променів
# Кути променів відносно напрямку машини (у градусах)
# -90 (ліво), -45 (діагональ), 0 (прямо), 45 (діагональ), 90 (право)
RAY_ANGLES = [-90, -45, 0, 45, 90]
MAX_VIEW_DISTANCE = 500  # Максимальна відстань, яку бачить радар (у пікселях)

class Raycaster:
    """
    Симуляція лідара/сенсорів. Випускає промені та вимірює відстань до трави.
    """
    def __init__(self, car_visual):
        self.visual = car_visual
        self.radars = []  # Тут зберігатимемо пари (точка дотику, відстань)

    def update(self):
        """Оновлює показники сенсорів."""
        self.radars.clear()
        
        car_x = self.visual.x
        car_y = self.visual.y
        car_angle = self.visual.angle

        for angle in RAY_ANGLES:
            # Розраховуємо глобальний кут променя
            ray_angle = car_angle + math.radians(angle)
            
            # Пускаємо промінь
            dist = 0
            found_edge = False
            
            # Крок перевірки (чим менше, тим точніше, але повільніше)
            step_size = 10 
            
            check_x = car_x
            check_y = car_y

            # "Йдемо" по променю, поки не вийдемо за межі траси або не досягнемо макс. дальності
            while dist < MAX_VIEW_DISTANCE:
                dist += step_size
                check_x = car_x + math.cos(ray_angle) * dist
                check_y = car_y + math.sin(ray_angle) * dist

                # Перевіряємо, чи точка все ще на дорозі
                # track.is_on_track має повертати True, якщо ми на асфальті
                if not track.is_on_track(check_x, check_y):
                    found_edge = True
                    break
            
            # Зберігаємо результат для цього променя
            # (координати кінця променя, відстань)
            self.radars.append(((check_x, check_y), dist))

    def get_data(self):
        """
        Повертає нормалізовані дані для нейромережі.
        Від 0.0 (стіна впритул) до 1.0 (вільно до горизонту).
        """
        return_values = []
        for _, dist in self.radars:
            # Нормалізація: ділимо на макс. дистанцію
            val = dist / MAX_VIEW_DISTANCE
            # Інвертуємо? (Залежить від логіки, зазвичай: 1 - далеко, 0 - близько)
            # Але часто для NN зручніше: 0 - далеко, 1 - близько (небезпека).
            # Давайте зробимо: 0 = стіна поруч, 1 = далеко/вільно.
            return_values.append(val)
        return return_values

    def draw(self, surface):
        """Малює промені для налагодження (debug)."""
        for pos, dist in self.radars:
            # Зелений - далеко, червоний - близько
            color = (0, 255, 0) if dist > 100 else (255, 0, 0)
            pygame.draw.line(surface, color, (self.visual.x, self.visual.y), pos, 1)
            pygame.draw.circle(surface, color, (int(pos[0]), int(pos[1])), 3)


class NeuralDriver:
    """
    Клас, який з'єднує машину з нейромережею (NEAT).
    """
    def __init__(self, car_visual, net):
        self.visual = car_visual
        self.car = car_visual.car
        self.raycaster = Raycaster(car_visual)
        self.net = net  # Сама нейронна мережа (об'єкт NEAT)
        
        # Для розрахунку нагороди (Fitness)
        self.distance_travelled = 0.0
        self.time_alive = 0.0
        self.avg_speed = 0.0

    def update(self, dt):
        # 1. Оновлюємо очі
        self.raycaster.update()
        
        # 2. Отримуємо вхідні дані для мозку
        # Входи: [5 променів, швидкість машини]
        inputs = self.raycaster.get_data()
        
        # Додаємо швидкість як ще один вхід (нормалізовану до макс. швидкості ~150)
        speed = self.car.get_speed()
        inputs.append(speed / 200.0) 
        
        # 3. Годуємо дані нейромережі
        # Вона повертає список виходів (наприклад, 2 значення)
        output = self.net.activate(inputs)
        
        # 4. Інтерпретуємо вихідні дані в команди керування
        # Припустимо:
        # output[0] -> Кермо (Steering). Від -1 до 1
        # output[1] -> Газ/Гальма (Throttle). >0 - газ, <0 - гальма
        
        steer_cmd = output[0] # NEAT зазвичай видає tanh (-1..1) або sigmoid (0..1)
        gas_cmd = output[1]

        # Застосовуємо фізику
        # Поворот
        if steer_cmd > 0.1:
            self.visual.angle += 2.5 * dt  # Right
        elif steer_cmd < -0.1:
            self.visual.angle -= 2.5 * dt  # Left
            
        # Газ / Гальма
        if gas_cmd > 0.5:
            self.car.accelerate(dt)
        elif gas_cmd < -0.5: # Якщо мережа вирішила сильно гальмувати
            self.car.brake(dt)
        else:
            pass # Рух накатом

        # Оновлення координат (стандартна фізика 2D)
        # Важливо: це дублює код з LocalHumanController, краще винести в спільний метод update_physics,
        # але поки залишимо тут для наочності.
        self.visual.prev_x = self.visual.x
        self.visual.prev_y = self.visual.y
        
        move_dist = self.car.get_speed() * 3.0 * dt # SPEED_TO_PIXELS = 3.0
        self.visual.x += math.cos(self.visual.angle) * move_dist
        self.visual.y += math.sin(self.visual.angle) * move_dist
        
        # Лічильники для фітнесу
        self.time_alive += dt
        self.distance_travelled += move_dist