#include "race.h"
#include <algorithm>

Race::Race(const Track& track, int totalLaps)
    : track(track),
    totalLaps(totalLaps),
    running(false),
    elapsedTime(0.0)
{
}

void Race::addCar(const std::shared_ptr<Car>& car) {
    participants.push_back(car);
    carTimers.emplace_back();
}

void Race::start() {
    running = true;
    elapsedTime = 0.0;
    for (auto& t : carTimers) {
        t.reset();
    }
}

void Race::stop() {
    running = false;
}

void Race::update(double dt) {
    if (!running) return;

    elapsedTime += dt;

    double trackLength = track.getLength();
    for (std::size_t i = 0; i < participants.size(); ++i) {
        auto& car = participants[i];
        if (!car || car->isFinished()) continue;

        int beforeLap = car->getCurrentLap();

        car->updatePosition(dt, trackLength);

        carTimers[i].update(dt);

        int afterLap = car->getCurrentLap();

        if (afterLap > beforeLap) {
            carTimers[i].startNewLap();
        }

        if (afterLap >= totalLaps) {
            car->setFinished(true);
            carTimers[i].finishRace();
        }
    }
}

const Track& Race::getTrack() const {
    return track;
}

int Race::getTotalLaps() const {
    return totalLaps;
}

double Race::getElapsedTime() const {
    return elapsedTime;
}

bool Race::isRunning() const {
    return running;
}

std::vector<std::shared_ptr<Car>> Race::getCars() const {
    return participants;
}

std::vector<std::shared_ptr<Car>> Race::getSortedByProgress() const {
    std::vector<std::shared_ptr<Car>> result = participants;

    double trackLength = track.getLength();

    std::sort(result.begin(), result.end(),
        [trackLength](const std::shared_ptr<Car>& a,
            const std::shared_ptr<Car>& b)
        {
            double progA = a->getCurrentLap() * trackLength + a->getPosition();
            double progB = b->getCurrentLap() * trackLength + b->getPosition();
            return progA > progB;
        });

    return result;
}

int Race::getCarPosition(const std::shared_ptr<Car>& car) const {
    auto sorted = getSortedByProgress();
    for (std::size_t i = 0; i < sorted.size(); ++i) {
        if (sorted[i] == car) {
            return static_cast<int>(i) + 1;
        }
    }
    return -1;
}

const Timer& Race::getCarTimer(std::size_t index) const {
    return carTimers.at(index);
}

std::vector<Timer> Race::getAllTimers() const {
    return carTimers;
}
