#pragma once

#include <memory>
#include <vector>
#include "car.h"
#include "track.h"
#include "ai_controller.h"

class PlayerController {
protected:
    std::shared_ptr<Car> car;

public:
    PlayerController(std::shared_ptr<Car> car);
    virtual ~PlayerController() = default;

    std::shared_ptr<Car> getCar() const;

    virtual void update(double dt, const Track& track) = 0;
};

class HumanPlayer : public PlayerController {
private:
    bool accelerating;
    bool braking;
    double steeringInput;

public:
    HumanPlayer(std::shared_ptr<Car> car);

    void setInput(bool accel, bool brake, double steer);

    virtual void update(double dt, const Track& track) override;
};

class AIPlayer : public PlayerController {
private:
    SimpleAIController ai;

public:
    AIPlayer(std::shared_ptr<Car> car,
        const std::vector<double>& waypoints,
        double tolerance = 5.0);

    virtual void update(double dt, const Track& track) override;
};
