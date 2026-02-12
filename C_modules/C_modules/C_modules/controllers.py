import math
import random
import track

# масштаб із "фізичної" швидкості (C++) в пікселі/сек
SPEED_TO_PIXELS = 3.0
TURN_SPEED = 2.5  # рад/сек при steer = 1.0


def _normalize_angle(a: float) -> float:
    """Нормалізує кут до діапазону [-pi, pi]."""
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


class CarVisual:
    """
    Візуальне представлення машини в 2D:
    координати, кут, колір, радіус для колізій + попередня позиція.
    """

    def __init__(self, car, x, y, angle, color, label, car_type="Base"):
        self.car = car
        self.x = x
        self.y = y
        self.prev_x = x
        self.prev_y = y
        self.angle = angle
        self.color = color
        self.label = label
        self.car_type = car_type
        self.radius = 10
        self.collision_cooldown = 0.0



class LocalHumanController:
    """Керування машиною з клавіатури (WASD або стрілки)."""

    def __init__(self, car_visual, up, down, left, right):
        self.visual = car_visual
        self.car = car_visual.car
        self.up = up
        self.down = down
        self.left = left
        self.right = right

    def update(self, pressed, dt):
        # Перед рухом запам’ятовуємо попередню позицію
        self.visual.prev_x = self.visual.x
        self.visual.prev_y = self.visual.y

        # Розгін / гальмування (через C++)
        if pressed[self.up]:
            self.car.accelerate(dt)
        if pressed[self.down]:
            self.car.brake(dt)

        # Поворот
        steer = 0.0
        if pressed[self.left]:
            steer -= 1.0
        if pressed[self.right]:
            steer += 1.0

        if steer != 0.0:
            self.visual.angle += steer * TURN_SPEED * dt

        # Переміщення в 2D
        speed = self.car.get_speed()
        distance = speed * SPEED_TO_PIXELS * dt
        self.visual.x += math.cos(self.visual.angle) * distance
        self.visual.y += math.sin(self.visual.angle) * distance


class SimpleAIDriver:
    """
    Простий AI:
    - їде по послідовності точок TRACK_POINTS (траєкторія);
    - якщо вилетів на траву — намагається повернутися на найближчу точку траси.
    """

    def __init__(self, car_visual):
        self.visual = car_visual
        self.car = car_visual.car
        # індекс поточної цільової точки траси
        self.target_index = 1  # стартуємо до другої точки, перша є стартом
        self.num_points = len(track.TRACK_POINTS) - 1  # остання = дублікат першої

    def _steer_to_target(self, target_x, target_y, dt):
        # кут до цілі
        dx = target_x - self.visual.x
        dy = target_y - self.visual.y
        desired = math.atan2(dy, dx)
        diff = _normalize_angle(desired - self.visual.angle)
        steer = _clamp(diff * 2.0, -1.0, 1.0)  # чим далі, тим сильніше повертаємо
        self.visual.angle += steer * TURN_SPEED * dt

    def update(self, dt):
        # перед рухом запам'ятовуємо попередні координати
        self.visual.prev_x = self.visual.x
        self.visual.prev_y = self.visual.y

        # якщо ми на траві – пріоритетно повертаємось до найближчої точки траси
        if not track.is_on_track(self.visual.x, self.visual.y):
            nearest = None
            best_d2 = float("inf")
            for px, py in track.TRACK_POINTS[:-1]:
                d2 = (px - self.visual.x) ** 2 + (py - self.visual.y) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    nearest = (px, py)

            if nearest is not None:
                self._steer_to_target(nearest[0], nearest[1], dt)
        else:
            # рух по основній траєкторії
            tx, ty = track.TRACK_POINTS[self.target_index]
            self._steer_to_target(tx, ty, dt)

            # якщо близько до поточної точки – переходимо до наступної
            if (self.visual.x - tx) ** 2 + (self.visual.y - ty) ** 2 < 35 ** 2:
                self.target_index = (self.target_index + 1) % self.num_points

        # простий контроль швидкості
        self.car.accelerate(dt * 0.8)
        speed = self.car.get_speed()
        max_speed = self.car.get_max_speed()
        if speed > max_speed * 0.9:
            self.car.brake(dt * 0.5)

        distance = self.car.get_speed() * SPEED_TO_PIXELS * dt
        self.visual.x += math.cos(self.visual.angle) * distance
        self.visual.y += math.sin(self.visual.angle) * distance


class ComplexAIDriver:
    """
    Складніший AI:
    - теж рухається по TRACK_POINTS;
    - сильніше гальмує перед поворотами;
    - вміє повертатися з трави.
    """

    def __init__(self, car_visual):
        self.visual = car_visual
        self.car = car_visual.car
        self.target_index = 1
        self.num_points = len(track.TRACK_POINTS) - 1

    def _steer_to_target(self, target_x, target_y, dt):
        dx = target_x - self.visual.x
        dy = target_y - self.visual.y
        desired = math.atan2(dy, dx)
        diff = _normalize_angle(desired - self.visual.angle)
        steer = _clamp(diff * 3.0, -1.0, 1.0)
        self.visual.angle += steer * TURN_SPEED * dt

    def update(self, dt):
        self.visual.prev_x = self.visual.x
        self.visual.prev_y = self.visual.y

        if not track.is_on_track(self.visual.x, self.visual.y):
            # режим повернення на трасу
            nearest = None
            best_d2 = float("inf")
            nearest_idx = 0
            for idx, (px, py) in enumerate(track.TRACK_POINTS[:-1]):
                d2 = (px - self.visual.x) ** 2 + (py - self.visual.y) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    nearest = (px, py)
                    nearest_idx = idx

            if nearest is not None:
                self._steer_to_target(nearest[0], nearest[1], dt)
                self.target_index = nearest_idx
        else:
            tx, ty = track.TRACK_POINTS[self.target_index]
            self._steer_to_target(tx, ty, dt)

            # якщо пройшли точку – наступна
            if (self.visual.x - tx) ** 2 + (self.visual.y - ty) ** 2 < 30 ** 2:
                self.target_index = (self.target_index + 1) % self.num_points

        # контроль швидкості: гальмуємо, якщо сильно швидко
        speed = self.car.get_speed()
        max_speed = self.car.get_max_speed()

        if speed < max_speed * 0.7:
            self.car.accelerate(dt)
        elif speed > max_speed * 0.9:
            self.car.brake(dt * 0.8)

        distance = self.car.get_speed() * SPEED_TO_PIXELS * dt
        self.visual.x += math.cos(self.visual.angle) * distance
        self.visual.y += math.sin(self.visual.angle) * distance


def handle_collisions(visuals):
    """
    Обробка колізій між усіма парами машин.
    Просте відштовхування + гальмування + невеликий розворот.
    """
    n = len(visuals)
    for i in range(n):
        for j in range(i + 1, n):
            a = visuals[i]
            b = visuals[j]

            if a.collision_cooldown > 0 or b.collision_cooldown > 0:
                continue

            dx = b.x - a.x
            dy = b.y - a.y
            dist = math.hypot(dx, dy)
            min_dist = a.radius + b.radius

            if dist < min_dist and dist > 0:
                nx = dx / dist
                ny = dy / dist
                overlap = min_dist - dist

                a.x -= nx * overlap * 0.5
                a.y -= ny * overlap * 0.5
                b.x += nx * overlap * 0.5
                b.y += ny * overlap * 0.5

                # м’яке гальмування (щоб не повністю зупинити)
                a.car.brake(0.2)
                b.car.brake(0.2)

                a.angle += random.uniform(-0.3, 0.3)
                b.angle += random.uniform(-0.3, 0.3)

                a.collision_cooldown = 0.4
                b.collision_cooldown = 0.4
