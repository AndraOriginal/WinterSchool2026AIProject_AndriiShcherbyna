#pragma once

#include <string>

class Car {
protected:
    std::string name;
    double maxSpeed;
    double speed;
    double acceleration;
    double fuel;
    double damage;
    double position;
    int currentLap;
    bool finished;
    double steeringInput;

public:
    Car(const std::string& name = "Car",
        double maxSpeed = 50.0,
        double acceleration = 5.0,
        double fuel = 100.0);

    virtual ~Car() = default;

    virtual void accelerate(double dt);
    virtual void brake(double dt);
    virtual void steer(double amount);
    virtual void updatePosition(double dt, double trackLength);

    void applyDamage(double amount);
    void consumeFuel(double amount);

    const std::string& getName() const;
    double getMaxSpeed() const;
    double getSpeed() const;
    double getAcceleration() const;
    double getFuel() const;
    double getDamage() const;
    double getPosition() const;
    int getCurrentLap() const;
    bool isFinished() const;

    void setPosition(double pos);
    void setFinished(bool value);
};
