# test.py – модульне тестування C++-класів mycpp
# Тестуємо:
#  - Car
#  - SportCar
#  - FormulaCar
#  - Truck
#
# Перевіряємо:
#  - збільшення швидкості при accelerate()
#  - зменшення швидкості при brake()
#  - швидкість не перевищує maxSpeed
#  - швидкість не падає нижче нуля

import mycpp


EPS = 1e-6


def run_single_car_test(car, label, dt_list_accel, dt_list_brake):
    print("=" * 60)
    print(f"Тест для типу: {label}")
    print(f"Назва: {car.get_name()}")
    print(f"Максимальна швидкість: {car.get_max_speed():.2f}")
    print(f"Початкова швидкість:   {car.get_speed():.2f}")
    print("-" * 60)

    # Етап 1 – розгін
    print("Етап 1: accelerate()")
    prev_speed = car.get_speed()
    for i, dt in enumerate(dt_list_accel, start=1):
        car.accelerate(dt)
        v = car.get_speed()
        print(f"  Крок {i:2d}, dt={dt:.2f}  ->  v={v:6.2f}")

        # Перевірки
        if v + EPS < prev_speed:
            print("   [ПОПЕРЕДЖЕННЯ] швидкість зменшилась під час розгону!")
        if v > car.get_max_speed() + EPS:
            print("   [ПОМИЛКА] швидкість перевищила maxSpeed!")
        prev_speed = v

    # Етап 2 – гальмування
    print("\nЕтап 2: brake()")
    prev_speed = car.get_speed()
    for i, dt in enumerate(dt_list_brake, start=1):
        car.brake(dt)
        v = car.get_speed()
        print(f"  Крок {i:2d}, dt={dt:.2f}  ->  v={v:6.2f}")

        # Перевірки
        if v - EPS > prev_speed:
            print("   [ПОПЕРЕДЖЕННЯ] швидкість зросла під час гальмування!")
        if v < -EPS:
            print("   [ПОМИЛКА] швидкість стала від’ємною!")
        prev_speed = v

    print("Фінальна швидкість:", f"{car.get_speed():.2f}")
    print("=" * 60)
    print()


def main():
    base = mycpp.Car("BaseCar", 50.0, 5.0, 100.0)
    sport = mycpp.SportCar("SportCar", 80.0, 10.0, 100.0)
    formula = mycpp.FormulaCar("FormulaCar", 100.0, 12.0, 100.0)
    truck = mycpp.Truck("Truck", 40.0, 4.0, 150.0)

    # 3 кроки розгону + 2 кроки гальмування
    accel_steps = [1.0, 1.0, 1.0]   # секунди
    brake_steps = [0.5, 1.0]

    print("\n\n*** МОДУЛЬНЕ ТЕСТУВАННЯ C++ КЛАСІВ ГОНОК ***\n")

    run_single_car_test(base, "Car (базовий)", accel_steps, brake_steps)
    run_single_car_test(sport, "SportCar", accel_steps, brake_steps)
    run_single_car_test(formula, "FormulaCar", accel_steps, brake_steps)
    run_single_car_test(truck, "Truck", accel_steps, brake_steps)

    print("Тест завершено. Перегляньте значення швидкостей і попередження.")
    print("Очікується, що SportCar та FormulaCar розганяються швидше,")
    print("а Truck – повільніше, швидкість ніде не виходить за [0, maxSpeed].")


if __name__ == "__main__":
    main()
