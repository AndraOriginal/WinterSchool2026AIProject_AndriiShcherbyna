#pragma once
#include "car.h"

class SportCar : public Car {
public:
    SportCar(const std::string& name = "SportCar",
        double maxSpeed = 80.0,
        double acceleration = 10.0,
        double fuel = 100.0);

    virtual void accelerate(double dt) override;
    virtual void brake(double dt) override;
    virtual void steer(double amount) override;
    virtual void updatePosition(double dt, double trackLength) override;
};
