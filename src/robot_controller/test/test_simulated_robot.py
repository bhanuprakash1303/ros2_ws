
from robot_controller.simulated_robot import SimulatedRobot


def test_initial_state():
    robot = SimulatedRobot()

    state = robot.get_state()

    assert state['x'] == 0.0
    assert state['y'] == 0.0
    assert state['battery'] == 100.0


def test_distance_calculation():
    robot = SimulatedRobot()

    distance = robot.distance_to(3.0, 4.0)

    assert distance == 5.0


def test_robot_movement():
    robot = SimulatedRobot()

    robot.move_towards(5.0, 0.0)

    assert robot.x > 0.0
    assert robot.x < 5.0
    assert robot.y == 0.0


def test_battery_consumption():
    robot = SimulatedRobot()

    initial_battery = robot.battery
    robot.move_towards(5.0, 0.0)

    assert robot.battery < initial_battery


def test_target_reached():
    robot = SimulatedRobot()

    completed = robot.move_towards(0.01, 0.0, dt=1.0)

    assert completed is True
    assert robot.distance_to(0.01, 0.0) < 0.001


def test_battery_never_negative():
    robot = SimulatedRobot()
    robot.battery = 0.01

    robot.move_towards(5.0, 0.0, dt=1.0)

    assert robot.battery >= 0.0
