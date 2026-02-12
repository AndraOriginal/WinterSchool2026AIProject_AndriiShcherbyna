#include "sport_car.h"

SportCar::SportCar(const std::string& name,
    double maxSpeed,
    double acceleration,
    double fuel)
    : Car(name, maxSpeed, acceleration, fuel)
{
}

void SportCar::accelerate(double dt) {
    if (finished || fuel <= 0.0) return;

    speed += acceleration * 1.5 * dt;
    if (speed > maxSpeed) {
        speed = maxSpeed;
    }

    consumeFuel(0.2 * dt * (speed / maxSpeed + 1.0));
}

void SportCar::brake(double dt) {
    if (finished) return;

    speed -= acceleration * 3.0 * dt;
    if (speed < 0.0) {
        speed = 0.0;
    }
}

void SportCar::steer(double amount) {
    steeringInput += amount * 2.0;
    if (steeringInput > 1.0) steeringInput = 1.0;
    if (steeringInput < -1.0) steeringInput = -1.0;
}

void SportCar::updatePosition(double dt, double trackLength) {
    Car::updatePosition(dt, trackLength);
}
