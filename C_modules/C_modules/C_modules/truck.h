#pragma once
#include "car.h"

class Truck : public Car {
public:
    Truck(const std::string& name = "Truck",
        double maxSpeed = 40.0,
        double acceleration = 4.0,
        double fuel = 150.0);

    virtual void accelerate(double dt) override;
    virtual void brake(double dt) override;
    virtual void steer(double amount) override;
    virtual void updatePosition(double dt, double trackLength) override;
};
