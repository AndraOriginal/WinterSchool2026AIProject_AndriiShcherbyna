#pragma once

#include <memory>
#include <vector>
#include "car.h"
#include "track.h"

class CollisionManager {
private:
    double carCollisionDistance;

public:
    CollisionManager(double carCollisionDistance = 2.0);

    void handleCarCollisions(std::vector<std::shared_ptr<Car>>& cars);
    void handleTrackLimits(std::shared_ptr<Car>& car, const Track& track);
};
