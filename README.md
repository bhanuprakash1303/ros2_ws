# ROS 2 Robot Action Control with Live Telemetry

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
flowchart LR
    A["ROS 2 Action Client"] <-->|"Goal / Feedback / Result"| B["Action Server"]
    B <--> C["Simulated Robot"]
    B --> D["MQTT Publisher"]
    D --> E["Mosquitto Broker"]
    E --> F["Node-RED Dashboard"]

    style A fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    style B fill:#dcfce7,stroke:#16a34a,color:#14532d
    style C fill:#dcfce7,stroke:#16a34a,color:#14532d
    style D fill:#fef3c7,stroke:#d97706,color:#78350f
    style E fill:#fef3c7,stroke:#d97706,color:#78350f
    style F fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
```

## Robot Execution Flow

The following diagram illustrates how a movement request is validated, executed, monitored, and completed.

```mermaid
flowchart LR
    A([Start]) --> B["Receive Goal"]
    B --> C{"Goal Valid?"}

    C -->|No / Busy / Low Battery| R["Rejected"]
    C -->|Yes| D["Accept Goal"]

    D --> E["Move Robot"]
    E --> F["Publish Feedback + MQTT"]
    F --> G{"Next State?"}

    G -->|Continue| E
    G -->|Target Reached| H["Completed"]
    G -->|Cancel Requested| I["Cancelled"]
    G -->|Timeout / Battery Empty| J["Aborted"]

    style A fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    style D fill:#dcfce7,stroke:#16a34a,color:#14532d
    style H fill:#dcfce7,stroke:#16a34a,color:#14532d
    style R fill:#fee2e2,stroke:#dc2626,color:#991b1b
    style I fill:#fef3c7,stroke:#d97706,color:#78350f
    style J fill:#fee2e2,stroke:#dc2626,color:#991b1b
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
├── nodered_data/
│   └── flows.json
│
├── .gitignore
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Installation and Execution

### Requirements

- Windows with Docker Desktop
- Docker Compose
- Git

### Clone the repository

Open Windows CMD:

```cmd
git clone https://github.com/bhanuprakash1303/ros2_ws.git
cd ros2_ws
```

### Build and start the project

```cmd
docker compose up --build -d
```

Check the running containers:

```cmd
docker compose ps
```

The ROS 2 container automatically starts the action server and demonstration client. The initial demonstration goal is `(5.0, 3.0)`.

### Access the dashboard

Open the following address in your browser:

http://localhost:1880/dashboard

The dashboard displays live robot telemetry, battery level, action status, and movement trajectory.

### Send a custom movement goal

Open a new Windows CMD window in the project directory.

Run the custom Python Action Client with its default target `(5.0, 3.0)`:

```cmd
docker exec -it ros2_autonomous_robot bash -c "source /opt/ros/jazzy/setup.bash && source /ros2_ws/install/setup.bash && ros2 run robot_controller move_robot_client"
```

To specify a different target, provide X and Y coordinates:

```cmd
docker exec -it ros2_autonomous_robot bash -c "source /opt/ros/jazzy/setup.bash && source /ros2_ws/install/setup.bash && ros2 run robot_controller move_robot_client 8 -8"
```

The client displays:

- Goal submission and acceptance.
- Live robot position.
- Remaining distance.
- Battery level.
- Final execution result.

**Cancel an active movement:**

Press `Ctrl + C` in the same CMD window running the Python Action Client.

The client sends a cancellation request to the action server and displays the cancellation response and final robot state.

### Stop the project

```cmd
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
