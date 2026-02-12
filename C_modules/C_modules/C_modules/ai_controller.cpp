#include "ai_controller.h"
#include <queue>
#include <limits>
#include <cmath>

std::vector<int> AIPathfinder::dijkstraShortestPath(
    int start,
    int goal,
    const Graph& graph)
{
    const int n = static_cast<int>(graph.size());
    const double INF = std::numeric_limits<double>::infinity();

    std::vector<double> dist(n, INF);
    std::vector<int> prev(n, -1);

    typedef std::pair<double, int> State;
    std::priority_queue<State, std::vector<State>, std::greater<State>> pq;

    dist[start] = 0.0;
    pq.push(State(0.0, start));

    while (!pq.empty()) {
        State top = pq.top();
        pq.pop();

        double d = top.first;
        int u = top.second;

        if (d > dist[u])
            continue;
        if (u == goal)
            break;

        const std::vector<std::pair<int, double>>& adj = graph[u];
        for (std::size_t i = 0; i < adj.size(); ++i) {
            int v = adj[i].first;
            double w = adj[i].second;

            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                prev[v] = u;
                pq.push(State(dist[v], v));
            }
        }
    }

    if (dist[goal] == INF) {
        return std::vector<int>();
    }

    std::vector<int> path;
    for (int v = goal; v != -1; v = prev[v]) {
        path.push_back(v);
    }
    std::reverse(path.begin(), path.end());
    return path;
}

SimpleAIController::SimpleAIController(std::shared_ptr<Car> car,
    const std::vector<double>& waypoints,
    double tolerance)
    : car(car),
    waypoints(waypoints),
    currentIndex(0),
    tolerance(tolerance)
{
}

void SimpleAIController::update(double dt, const Track& /*track*/) {
    if (!car || car->isFinished()) return;
    if (waypoints.empty()) return;

    double pos = car->getPosition();
    double target = waypoints[currentIndex];

    if (pos >= target && currentIndex + 1 < waypoints.size()) {
        currentIndex++;
        target = waypoints[currentIndex];
    }

    double diff = target - pos;

    if (std::fabs(diff) < tolerance) {
        car->brake(dt * 0.2);
    }
    else if (diff > 0) {
        car->accelerate(dt);
    }
    else {
        car->brake(dt);
    }
}
