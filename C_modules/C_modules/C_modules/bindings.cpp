#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <memory>

#include "car.h"
#include "track.h"
#include "timer.h"
#include "race.h"
#include "collision_manager.h"
#include "ai_controller.h"
#include "sport_car.h"
#include "formula_car.h"
#include "truck.h"
#include "player_controller.h"


namespace py = pybind11;

PYBIND11_MODULE(mycpp, m) {
    m.doc() = "Racetrack backend module implemented in C++";

    // ===== Car =====
    py::class_<Car, std::shared_ptr<Car>>(m, "Car")
        .def(py::init<const std::string&, double, double, double>(),
            py::arg("name") = "Car",
            py::arg("max_speed") = 50.0,
            py::arg("acceleration") = 5.0,
            py::arg("fuel") = 100.0)
        .def("accelerate", &Car::accelerate, py::arg("dt"))
        .def("brake", &Car::brake, py::arg("dt"))
        .def("steer", &Car::steer, py::arg("amount"))
        .def("update_position", &Car::updatePosition,
            py::arg("dt"), py::arg("track_length"))
        .def("get_name", &Car::getName)
        .def("get_max_speed", &Car::getMaxSpeed)
        .def("get_speed", &Car::getSpeed)
        .def("get_acceleration", &Car::getAcceleration)
        .def("get_fuel", &Car::getFuel)
        .def("get_damage", &Car::getDamage)
        .def("get_position", &Car::getPosition)
        .def("get_current_lap", &Car::getCurrentLap)
        .def("is_finished", &Car::isFinished)
        .def("set_position", &Car::setPosition)
        .def("set_finished", &Car::setFinished);
    
    py::class_<SportCar, Car, std::shared_ptr<SportCar>>(m, "SportCar")
        .def(py::init<const std::string&, double, double, double>(),
            py::arg("name") = "SportCar",
            py::arg("max_speed") = 80.0,
            py::arg("acceleration") = 10.0,
            py::arg("fuel") = 100.0);

    py::class_<FormulaCar, Car, std::shared_ptr<FormulaCar>>(m, "FormulaCar")
        .def(py::init<const std::string&, double, double, double>(),
            py::arg("name") = "FormulaCar",
            py::arg("max_speed") = 100.0,
            py::arg("acceleration") = 12.0,
            py::arg("fuel") = 100.0);

    py::class_<Truck, Car, std::shared_ptr<Truck>>(m, "Truck")
        .def(py::init<const std::string&, double, double, double>(),
            py::arg("name") = "Truck",
            py::arg("max_speed") = 40.0,
            py::arg("acceleration") = 4.0,
            py::arg("fuel") = 150.0);


    // ===== Track =====
    py::class_<Track>(m, "Track")
        .def(py::init<const std::string&, double, int, int>(),
            py::arg("name") = "Simple track",
            py::arg("length") = 1000.0,
            py::arg("turns") = 5,
            py::arg("difficulty") = 1)
        .def("get_name", &Track::getName)
        .def("get_length", &Track::getLength)
        .def("get_turns", &Track::getTurns)
        .def("get_difficulty", &Track::getDifficulty)
        .def("set_difficulty", &Track::setDifficulty);

    // ===== Timer =====
    py::class_<Timer>(m, "Timer")
        .def(py::init<>())
        .def("reset", &Timer::reset)
        .def("update", &Timer::update, py::arg("dt"))
        .def("start_new_lap", &Timer::startNewLap)
        .def("finish_race", &Timer::finishRace)
        .def("get_current_time", &Timer::getCurrentTime)
        .def("get_total_time", &Timer::getTotalTime)
        .def("get_lap_times", &Timer::getLapTimes,
            py::return_value_policy::reference_internal);

    // ===== Race =====
    py::class_<Race>(m, "Race")
        .def(py::init<const Track&, int>(),
            py::arg("track"),
            py::arg("total_laps") = 3)
        .def("add_car", &Race::addCar)
        .def("start", &Race::start)
        .def("stop", &Race::stop)
        .def("update", &Race::update, py::arg("dt"))
        .def("get_track", &Race::getTrack,
            py::return_value_policy::reference_internal)
        .def("get_total_laps", &Race::getTotalLaps)
        .def("get_elapsed_time", &Race::getElapsedTime)
        .def("is_running", &Race::isRunning)
        .def("get_cars", &Race::getCars)
        .def("get_sorted_by_progress", &Race::getSortedByProgress)
        .def("get_car_position", &Race::getCarPosition, py::arg("car"))
        .def("get_car_timer", &Race::getCarTimer,
            py::arg("index"), py::return_value_policy::copy)
        .def("get_all_timers", &Race::getAllTimers);

    // ===== CollisionManager =====
    py::class_<CollisionManager>(m, "CollisionManager")
        .def(py::init<double>(),
            py::arg("car_collision_distance") = 2.0)
        .def("handle_car_collisions", &CollisionManager::handleCarCollisions)
        .def("handle_track_limits", &CollisionManager::handleTrackLimits);

    // ===== SimpleAIController =====
    py::class_<SimpleAIController>(m, "SimpleAIController")
        .def(py::init<std::shared_ptr<Car>,
            const std::vector<double>&,
            double>(),
            py::arg("car"),
            py::arg("waypoints"),
            py::arg("tolerance") = 5.0)
        .def("update", &SimpleAIController::update,
            py::arg("dt"),
            py::arg("track"));
    
    py::class_<PlayerController, std::shared_ptr<PlayerController>>(m, "PlayerController")
        .def("get_car", &PlayerController::getCar)
        .def("update", &PlayerController::update,
            py::arg("dt"), py::arg("track"));

    py::class_<HumanPlayer, PlayerController, std::shared_ptr<HumanPlayer>>(m, "HumanPlayer")
        .def(py::init<std::shared_ptr<Car>>(), py::arg("car"))
        .def("set_input", &HumanPlayer::setInput,
            py::arg("accelerate"),
            py::arg("brake"),
            py::arg("steer"));

    py::class_<AIPlayer, PlayerController, std::shared_ptr<AIPlayer>>(m, "AIPlayer")
        .def(py::init<std::shared_ptr<Car>, const std::vector<double>&, double>(),
            py::arg("car"),
            py::arg("waypoints"),
            py::arg("tolerance") = 5.0);


    // ===== Dijkstra (AIPathfinder) =====
    m.def("dijkstra_shortest_path",
        &AIPathfinder::dijkstraShortestPath,
        py::arg("start"),
        py::arg("goal"),
        py::arg("graph"),
        "Compute shortest path using Dijkstra algorithm.\n"
        "graph: list[list[(neighbor, cost)]].");
}
