#pragma once
#include "car.h"

class FormulaCar : public Car {
public:
    FormulaCar(const std::string& name = "FormulaCar",
        double maxSpeed = 100.0,
        double acceleration = 12.0,
        double fuel = 100.0);

    virtual void accelerate(double dt) override;
    virtual void brake(double dt) override;
    virtual void steer(double amount) override;
    virtual void updatePosition(double dt, double trackLength) override;
};
