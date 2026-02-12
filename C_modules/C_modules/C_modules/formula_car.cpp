#include "formula_car.h"

FormulaCar::FormulaCar(const std::string& name,
    double maxSpeed,
    double acceleration,
    double fuel)
    : Car(name, maxSpeed, acceleration, fuel)
{
}

void FormulaCar::accelerate(double dt) {
    if (finished || fuel <= 0.0) return;

    double damageFactor = 1.0 - damage / 150.0;
    if (damageFactor < 0.2) {
        damageFactor = 0.2;
    }

    speed += acceleration * damageFactor * dt;
    if (speed > maxSpeed) {
        speed = maxSpeed;
    }

    consumeFuel(0.25 * dt * (speed / maxSpeed + 1.0));
}

void FormulaCar::brake(double dt) {
    if (finished) return;

    speed -= acceleration * 2.5 * dt;
    if (speed < 0.0) {
        speed = 0.0;
    }
}

void FormulaCar::steer(double amount) {
    steeringInput += amount * 1.8;
    if (steeringInput > 1.0) steeringInput = 1.0;
    if (steeringInput < -1.0) steeringInput = -1.0;
}

void FormulaCar::updatePosition(double dt, double trackLength) {
    Car::updatePosition(dt, trackLength);
}
