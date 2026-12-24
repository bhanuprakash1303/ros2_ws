\# ROS 2 Simulated Robot with Action Control and Live Monitoring



A containerized ROS 2 project featuring a simulated mobile robot, custom action server, real-time telemetry, MQTT communication, and a Node-RED dashboard.



\## Project Overview



This project implements a simulated robot using ROS 2 Jazzy and Python. The robot can move towards specified X/Y coordinates while continuously reporting its position, remaining distance, and battery level.



A custom ROS 2 Action Server manages movement requests, provides real-time feedback, and handles cancellation and goal rejection. MQTT is used to transmit robot telemetry and action status to a Node-RED dashboard for live visualization.



\## Features



\- Simulated robot movement in a 2D coordinate system.

\- Custom ROS 2 Action Server and Action Client.

\- Real-time feedback containing position, distance, and battery level.

\- Goal validation and rejection of invalid coordinates.

\- Cancellation of active movement goals.

\- Rejection of concurrent movement goals.

\- Movement timeout handling.

\- Battery consumption simulation.

\- Low-battery protection with a 20% threshold.

\- MQTT telemetry and retained action-status messages.

\- Live Node-RED dashboard with:

&#x20; - X/Y position over time.

&#x20; - Battery level indicator.

&#x20; - Robot action status.

&#x20; - X–Y trajectory scatter chart.

\- Docker Compose-based deployment.



\## System Architecture

flowchart TB
    Client["ROS 2 Action Client"]
    Server["ROS 2 Action Server"]
    Robot["Simulated Robot"]
    MQTT["MQTT Publisher"]
    Broker["Eclipse Mosquitto"]
    Dashboard["Node-RED Dashboard"]

    Client <-->|Goal, Feedback, Result| Server
    Server --> Robot
    Robot --> Server
    Server --> MQTT
    MQTT -->|Telemetry and Action Status| Broker
    Broker -->|MQTT Subscription| Dashboard


\## Technologies Used



| Technology | Purpose |

|---|---|

| ROS 2 Jazzy | Robot communication and action handling |

| Python | Robot simulation and control |

| Docker | Containerization |

| Docker Compose | Multi-container deployment |

| MQTT | Telemetry communication |

| Eclipse Mosquitto | MQTT broker |

| Node-RED | Dashboard and visualization |

Robot Execution Flow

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

\## Project Structure



```text

ros2\_ws/

├── src/

│   ├── robot\_controller/

│   │   ├── robot\_controller/

│   │   │   ├── simulated\_robot.py

│   │   │   ├── move\_robot\_server.py

│   │   │   ├── move\_robot\_client.py

│   │   │   └── mqtt\_publisher.py

│   │   ├── test/

│   │   ├── package.xml

│   │   └── setup.py

│   │

│   └── robot\_interfaces/

│       ├── action/

│       │   └── MoveRobot.action

│       ├── CMakeLists.txt

│       └── package.xml

│

├── mosquitto/

├── Dockerfile

└── docker-compose.yml

```



\## Installation and Execution



\### Requirements



\- Docker Desktop

\- Docker Compose



\### Start the project



Clone the repository:



```bash

git clone YOUR\_REPOSITORY\_URL

cd ros2\_ws

```



Build and start the containers:



```bash

docker compose up --build -d

```



Check running containers:



```bash

docker compose ps

```



\### Access the dashboard



Open:



http://localhost:1880



\## ROS 2 Action Interface



The custom `MoveRobot.action` interface accepts target coordinates:



\*\*Goal\*\*

```text

float64 target\_x

float64 target\_y

```



\*\*Result\*\*

```text

bool success

float64 final\_x

float64 final\_y

float64 battery\_remaining

string message

```



\*\*Feedback\*\*

```text

float64 current\_x

float64 current\_y

float64 distance\_remaining

float64 battery\_remaining

```



\## MQTT Topics



| Topic | Description |

|---|---|

| `robot/status` | Robot position and battery telemetry |

| `robot/action\_status` | Current action status |



\## Testing



The project includes automated tests for the simulated robot and practical integration tests.



Verified functionality:

\- Robot movement and position updates.

\- Battery consumption.

\- Successful action execution.

\- Action cancellation.

\- Invalid goal rejection.

\- MQTT communication.

\- Node-RED dashboard updates.

\- Docker Compose deployment.



\## Future Improvements



\- Persistent robot state across container restarts.

\- Additional robot navigation capabilities.

\- Improved dashboard visualization.

\- Automated integration testing.



\## Author



\*\*Bhanu Prakash Chittaru\*\*



MSc Control, Computer \& Communications Engineering  

Technische Hochschule Mittelhessen (THM), Germany



