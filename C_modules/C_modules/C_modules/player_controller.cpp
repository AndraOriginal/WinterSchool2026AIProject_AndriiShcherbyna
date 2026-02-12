#include "player_controller.h"

PlayerController::PlayerController(std::shared_ptr<Car> car)
    : car(car)
{
}

std::shared_ptr<Car> PlayerController::getCar() const {
    return car;
}


HumanPlayer::HumanPlayer(std::shared_ptr<Car> car)
    : PlayerController(car),
    accelerating(false),
    braking(false),
    steeringInput(0.0)
{
}

void HumanPlayer::setInput(bool accel, bool brake, double steer) {
    accelerating = accel;
    braking = brake;
    steeringInput = steer;
}

void HumanPlayer::update(double dt, const Track& track) {
    (void)track;

    if (!car || car->isFinished()) return;

    if (accelerating) {
        car->accelerate(dt);
    }
    if (braking) {
        car->brake(dt);
    }
    if (steeringInput != 0.0) {
        car->steer(steeringInput);
    }
}


AIPlayer::AIPlayer(std::shared_ptr<Car> car,
    const std::vector<double>& waypoints,
    double tolerance)
    : PlayerController(car),
    ai(car, waypoints, tolerance)
{
}

void AIPlayer::update(double dt, const Track& track) {
    ai.update(dt, track);
}
