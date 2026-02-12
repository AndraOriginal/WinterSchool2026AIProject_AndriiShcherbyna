#pragma once

#include <memory>
#include <vector>
#include "track.h"
#include "car.h"
#include "timer.h"

class Race {
private:
    Track track;
    int totalLaps;
    bool running;
    double elapsedTime;
    std::vector<std::shared_ptr<Car>> participants;
    std::vector<Timer> carTimers;

public:
    Race(const Track& track, int totalLaps = 3);

    void addCar(const std::shared_ptr<Car>& car);

    void start();
    void stop();
    void update(double dt);

    const Track& getTrack() const;
    int getTotalLaps() const;
    double getElapsedTime() const;
    bool isRunning() const;

    std::vector<std::shared_ptr<Car>> getCars() const;
    std::vector<std::shared_ptr<Car>> getSortedByProgress() const;

    int getCarPosition(const std::shared_ptr<Car>& car) const;

    const Timer& getCarTimer(std::size_t index) const;
    std::vector<Timer> getAllTimers() const;
};
