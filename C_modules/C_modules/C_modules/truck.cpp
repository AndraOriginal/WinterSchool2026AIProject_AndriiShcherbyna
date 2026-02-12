#include "truck.h"

Truck::Truck(const std::string& name,
    double maxSpeed,
    double acceleration,
    double fuel)
    : Car(name, maxSpeed, acceleration, fuel)
{
}

void Truck::accelerate(double dt) {
    if (finished || fuel <= 0.0) return;

    speed += acceleration * 0.8 * dt;
    if (speed > maxSpeed) {
        speed = maxSpeed;
    }

    consumeFuel(0.1 * dt * (speed / maxSpeed + 1.0));
}

void Truck::brake(double dt) {
    if (finished) return;

    speed -= acceleration * 1.5 * dt;
    if (speed < 0.0) {
        speed = 0.0;
    }
}

void Truck::steer(double amount) {
    steeringInput += amount * 0.8;
    if (steeringInput > 1.0) steeringInput = 1.0;
    if (steeringInput < -1.0) steeringInput = -1.0;
}

void Truck::updatePosition(double dt, double trackLength) {
    Car::updatePosition(dt, trackLength);
}
