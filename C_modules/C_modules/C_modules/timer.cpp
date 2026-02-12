#include "timer.h"

Timer::Timer()
    : currentTime(0.0),
    totalTime(0.0)
{
}

void Timer::reset() {
    currentTime = 0.0;
    totalTime = 0.0;
    lapTimes.clear();
}

void Timer::update(double dt) {
    currentTime += dt;
    totalTime += dt;
}

void Timer::startNewLap() {
    lapTimes.push_back(currentTime);
    currentTime = 0.0;
}

void Timer::finishRace() {
}

double Timer::getCurrentTime() const {
    return currentTime;
}

double Timer::getTotalTime() const {
    return totalTime;
}

const std::vector<double>& Timer::getLapTimes() const {
    return lapTimes;
}
