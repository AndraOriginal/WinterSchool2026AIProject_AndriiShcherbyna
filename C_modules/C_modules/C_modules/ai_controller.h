#pragma once

#include <vector>
#include <memory>
#include <utility>
#include "car.h"
#include "track.h"


using Graph = std::vector<std::vector<std::pair<int, double>>>;

class AIPathfinder {
public:
    static std::vector<int> dijkstraShortestPath(
        int start,
        int goal,
        const Graph& graph);
};

class SimpleAIController {
private:
    std::shared_ptr<Car> car;
    std::vector<double> waypoints;
    std::size_t currentIndex;
    double tolerance;

public:
    SimpleAIController(std::shared_ptr<Car> car,
        const std::vector<double>& waypoints,
        double tolerance = 5.0);

    void update(double dt, const Track& track);
};
