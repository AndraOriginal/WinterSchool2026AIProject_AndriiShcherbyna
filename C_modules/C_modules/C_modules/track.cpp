#include "track.h"

Track::Track(const std::string& name,
    double length,
    int turns,
    int difficulty)
    : name(name),
    length(length),
    turns(turns),
    difficulty(difficulty)
{
}

const std::string& Track::getName() const { return name; }
double Track::getLength() const { return length; }
int Track::getTurns() const { return turns; }
int Track::getDifficulty() const { return difficulty; }

void Track::setDifficulty(int value) {
    difficulty = value;
}
