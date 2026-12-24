FROM osrf/ros:jazzy-desktop

WORKDIR /ros2_ws

COPY src /ros2_ws/src

RUN apt-get update && apt-get install -y \
    python3-colcon-common-extensions \
    python3-paho-mqtt \
    && rm -rf /var/lib/apt/lists/*

RUN . /opt/ros/jazzy/setup.sh && \
    colcon build

RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc && \
    echo "source /ros2_ws/install/setup.bash" >> /root/.bashrc

CMD ["bash", "-c", "source /opt/ros/jazzy/setup.bash && source /ros2_ws/install/setup.bash && ros2 run robot_controller move_robot_server"]