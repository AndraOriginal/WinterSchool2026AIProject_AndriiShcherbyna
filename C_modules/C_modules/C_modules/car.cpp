#include "car.h"
#include <algorithm>

Car::Car(const std::string& name,
    double maxSpeed,
    double acceleration,
    double fuel)
    : name(name),
    maxSpeed(maxSpeed),
    speed(0.0),
    acceleration(acceleration),
    fuel(fuel),
    damage(0.0),
    position(0.0),
    currentLap(0),
    finished(false),
    steeringInput(0.0)
{
}

void Car::accelerate(double dt) {
    if (finished || fuel <= 0.0) return;

    speed += acceleration * dt;
    if (speed > maxSpeed) {
        speed = maxSpeed;
    }

    consumeFuel(0.1 * dt * (speed / maxSpeed + 1.0));
}

void Car::brake(double dt) {
    if (finished) return;

    speed -= acceleration * 2.0 * dt;
    if (speed < 0.0) {
        speed = 0.0;
    }
}

void Car::steer(double amount) {
    steeringInput += amount;
    if (steeringInput > 1.0)  steeringInput = 1.0;
    if (steeringInput < -1.0) steeringInput = -1.0;
}

void Car::updatePosition(double dt, double trackLength) {
    if (finished) return;

    double delta = speed * dt;
    position += delta;

    while (position >= trackLength) {
        position -= trackLength;
        currentLap++;
    }
}

void Car::applyDamage(double amount) {
    damage += amount;
    if (damage > 100.0) {
        damage = 100.0;
    }

    double factor = 1.0 - damage / 200.0;
    if (factor < 0.0) factor = 0.0;
    speed *= factor;
}

void Car::consumeFuel(double amount) {
    fuel -= amount;
    if (fuel < 0.0) fuel = 0.0;
    if (fuel == 0.0) {
        speed = 0.0;
    }
}

const std::string& Car::getName() const { return name; }
double Car::getMaxSpeed()   const { return maxSpeed; }
double Car::getSpeed()      const { return speed; }
double Car::getAcceleration() const { return acceleration; }
double Car::getFuel()       const { return fuel; }
double Car::getDamage()     const { return damage; }
double Car::getPosition()   const { return position; }
int    Car::getCurrentLap() const { return currentLap; }
bool   Car::isFinished()    const { return finished; }

void Car::setPosition(double pos) {
    position = pos;
}

void Car::setFinished(bool value) {
    finished = value;
    if (finished) {
        speed = 0.0;
    }
}
