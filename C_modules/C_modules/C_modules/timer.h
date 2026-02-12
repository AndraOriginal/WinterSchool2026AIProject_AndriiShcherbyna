#pragma once

#include <vector>

class Timer {
private:
    double currentTime;
    double totalTime;
    std::vector<double> lapTimes;

public:
    Timer();

    void reset();
    void update(double dt);
    void startNewLap();
    void finishRace();

    double getCurrentTime() const;
    double getTotalTime() const;
    const std::vector<double>& getLapTimes() const;
};
