# ROS 2 Simulated Robot with Action Control and Live Monitoring

A containerized ROS 2 project featuring a simulated mobile robot, custom action server, real-time telemetry, MQTT communication, and a live Node-RED dashboard.

## Project Overview

This project implements a simulated mobile robot using ROS 2 Jazzy and Python. The robot moves towards specified X/Y coordinates while continuously reporting its position, remaining distance, and battery level.

A custom ROS 2 Action Server manages movement requests, provides real-time feedback, and handles cancellation, goal rejection, and timeout conditions.

MQTT transmits robot telemetry and action status to a Node-RED dashboard for live visualization.

## Features

- 2D simulated robot movement.
- Custom ROS 2 Action Server and Action Client.
- Real-time position, distance, and battery feedback.
- Goal validation and rejection of invalid coordinates.
- Cancellation of active movement goals.
- Rejection of concurrent movement goals.
- Movement timeout handling.
- Simulated battery consumption.
- Low-battery protection with a 20% threshold.
- MQTT telemetry and retained action-status messages.
- Live Node-RED dashboard featuring:
  - X/Y position over time.
  - Battery level indicator.
  - Robot action status.
  - X-Y trajectory visualization.
- Docker Compose-based deployment.

## System Architecture

The following diagram illustrates the communication between the ROS 2 components, MQTT broker, and monitoring dashboard.

```mermaid
flowchart TB
    Client["ROS 2 Action Client"]
    Server["ROS 2 Action Server"]
    Robot["Simulated Robot"]
    MQTT["MQTT Publisher"]
    Broker["Eclipse Mosquitto"]
    Dashboard["Node-RED Dashboard"]

    Client <-->|"Goal, Feedback, Result"| Server
    Server --> Robot
    Robot --> Server
    Server --> MQTT
    MQTT --> Broker
    Broker -->|"Telemetry and Action Status"| Dashboard
```

## Robot Execution Flow

The following diagram illustrates how a movement request is validated, executed, monitored, and completed.

```mermaid
flowchart TD
    A([Start]) --> B["Receive Movement Goal"]
    B --> C{"Valid Coordinates?"}
    C -->|No| R["Reject Goal"]
    C -->|Yes| D{"Another Goal Active?"}
    D -->|Yes| R
    D -->|No| E{"Battery at least 20%?"}
    E -->|No| R
    E -->|Yes| F["Accept Goal"]
    F --> G["Move Robot Towards Target"]
    G --> H["Publish Position and Battery Feedback"]
    H --> I["Publish MQTT Telemetry"]
    I --> J{"Cancel Requested?"}
    J -->|Yes| K["Cancel Movement"]
    J -->|No| L{"Timeout or Battery Empty?"}
    L -->|Yes| M["Abort Movement"]
    L -->|No| N{"Target Reached?"}
    N -->|No| G
    N -->|Yes| O["Complete Movement"]

    R --> P([End])
    K --> P
    M --> P
    O --> P
```

## Technologies Used

| Technology | Purpose |
|---|---|
| ROS 2 Jazzy | Robot communication and action handling |
| Python | Robot simulation and control |
| Docker | Containerization |
| Docker Compose | Multi-container deployment |
| MQTT | Telemetry communication |
| Eclipse Mosquitto | MQTT broker |
| Node-RED | Dashboard and visualization |

## Project Structure

```text
ros2_ws/
│
├── src/
│   ├── robot_controller/
│   │   ├── robot_controller/
│   │   │   ├── simulated_robot.py
│   │   │   ├── move_robot_server.py
│   │   │   ├── move_robot_client.py
│   │   │   ├── robot_monitor.py
│   │   │   ├── robot_service.py
│   │   │   └── robot_status.py
│   │   ├── test/
│   │   ├── package.xml
│   │   └── setup.py
│   │
│   └── robot_interfaces/
│       ├── action/
│       │   └── MoveRobot.action
│       ├── CMakeLists.txt
│       └── package.xml
│
├── mosquitto/
│   └── config/
│       └── mosquitto.conf
│
├── nodered/
│   ├── Dockerfile
│   └── flows.json
│
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Installation and Execution

### Requirements

- Docker Desktop
- Docker Compose
- Git

### Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd ros2-robot-portfolio
```

Replace `YOUR_REPOSITORY_URL` with your GitHub repository URL.

### Build and start the project

```bash
docker compose up --build -d
```

Check the running containers:

```bash
docker compose ps
```

The ROS 2 container automatically starts the action server and demonstration client. The initial demonstration goal is `(5.0, 3.0)`.

### Access the dashboard

Open:

http://localhost:1880/dashboard

The dashboard displays live robot telemetry, battery level, action status, and movement trajectory.

### Send another movement goal

Open a terminal in the project directory and run:

```bash
docker compose exec robot bash
```

Inside the container, source the ROS 2 environment:

```bash
source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash
```

Send a movement goal:

```bash
ros2 action send_goal /move_robot robot_interfaces/action/MoveRobot "{target_x: -3.0, target_y: 4.0}" --feedback
```

### Stop the project

```bash
docker compose down
```

## ROS 2 Action Interface

The custom `MoveRobot.action` interface defines the goal, result, and feedback.

**Goal**

```text
float64 target_x
float64 target_y
---
```

**Result**

```text
bool success
float64 final_x
float64 final_y
float64 battery_remaining
string message
---
```

**Feedback**

```text
float64 current_x
float64 current_y
float64 distance_remaining
float64 battery_remaining
```

## MQTT Topics

| Topic | Description |
|---|---|
| `robot/status` | Robot position and battery telemetry |
| `robot/action_status` | Current action status |

Action status messages include `IDLE`, `MOVING`, `COMPLETED`, `CANCELLED`, `REJECTED`, and `ABORTED`.

## Testing

The project includes automated unit tests and practical integration testing.

**Automated test results:**

- 9 tests executed.
- 0 errors.
- 0 failures.
- 1 skipped copyright test.

**Verified functionality:**

- Robot movement and position updates.
- Battery consumption.
- Successful action execution.
- Action cancellation.
- Invalid goal rejection.
- Low-battery protection.
- MQTT communication.
- Node-RED dashboard updates.
- Docker Compose deployment.

## Future Improvements

- Persistent robot state across container restarts.
- Additional robot navigation capabilities.
- Improved dashboard visualization.
- Automated integration testing.

## Author

**Bhanu Prakash Chittaru**

MSc Control, Computer & Communications Engineering  
Technische Hochschule Mittelhessen (THM), Germany


