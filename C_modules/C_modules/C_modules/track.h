#pragma once

#include <string>

class Track {
private:
    std::string name;
    double length;
    int turns;
    int difficulty; // 1..5

public:
    Track(const std::string& name = "Simple track",
        double length = 1000.0,
        int turns = 5,
        int difficulty = 1);

    const std::string& getName() const;
    double getLength() const;
    int getTurns() const;
    int getDifficulty() const;

    void setDifficulty(int value);
};
