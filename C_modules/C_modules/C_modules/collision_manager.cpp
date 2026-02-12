#include "collision_manager.h"
#include <cmath>

CollisionManager::CollisionManager(double carCollisionDistance)
    : carCollisionDistance(carCollisionDistance)
{
}

void CollisionManager::handleCarCollisions(std::vector<std::shared_ptr<Car>>& cars) {
    std::size_t n = cars.size();
    for (std::size_t i = 0; i < n; ++i) {
        for (std::size_t j = i + 1; j < n; ++j) {
            auto& a = cars[i];
            auto& b = cars[j];

            if (!a || !b) continue;

            double dist = std::abs(a->getPosition() - b->getPosition());

            if (dist < carCollisionDistance &&
                a->getCurrentLap() == b->getCurrentLap())
            {
                a->applyDamage(10.0);
                b->applyDamage(10.0);

                a->brake(0.5);
                b->brake(0.5);
            }
        }
    }
}

void CollisionManager::handleTrackLimits(std::shared_ptr<Car>& car, const Track&) {
    (void)car;
}
