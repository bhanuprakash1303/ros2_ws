import json
import threading
import time

import paho.mqtt.client as mqtt
import rclpy

from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from robot_controller.simulated_robot import SimulatedRobot
from robot_interfaces.action import MoveRobot


class MoveRobotServer(Node):

    def __init__(self):
        super().__init__('move_robot_server')

        self.robot = SimulatedRobot()
        self.goal_active = False
        self.goal_lock = threading.Lock()

        self.action_status = 'IDLE'
        self.status_lock = threading.Lock()

        self.mqtt_client = mqtt.Client()
        self.mqtt_client.on_connect = self.on_mqtt_connect
        self.mqtt_client.on_disconnect = self.on_mqtt_disconnect

        self.mqtt_client.connect_async('mqtt', 1883, 60)
        self.mqtt_client.loop_start()

        self.action_server = ActionServer(
            self,
            MoveRobot,
            'move_robot',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=ReentrantCallbackGroup()
        )

        self.get_logger().info('Robot action server ready!')
        self.get_logger().info('MQTT publisher configured')

    def on_mqtt_connect(self, client, userdata, flags, rc):
        self.get_logger().info(f'MQTT connected: {rc}')

        if rc == 0:
            with self.status_lock:
                status = self.action_status

            self.publish_action_status(status)

    def on_mqtt_disconnect(self, client, userdata, rc):
        self.get_logger().warning(f'MQTT disconnected: {rc}')

    def publish_action_status(self, status):
        with self.status_lock:
            self.action_status = status

        info = self.mqtt_client.publish(
            'robot/action_status',
            status,
            qos=1,
            retain=True
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            self.get_logger().warning(
                f'MQTT status publish failed: {info.rc}'
            )
        else:
            self.get_logger().info(
                f'Robot status published: {status}'
            )

    def publish_mqtt_status(self):
        state = self.robot.get_state()

        data = {
            'x': state['x'],
            'y': state['y'],
            'battery': state['battery']
        }

        info = self.mqtt_client.publish(
            'robot/status',
            json.dumps(data)
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            self.get_logger().warning(
                f'MQTT publish failed: {info.rc}'
            )

    def goal_callback(self, goal_request):

        valid_coordinates = (
            -10 <= goal_request.target_x <= 10 and
            -10 <= goal_request.target_y <= 10
        )

        if not valid_coordinates:
            self.get_logger().warning(
                'Goal rejected: invalid coordinates'
            )

            with self.goal_lock:
                active = self.goal_active

            if not active:
                self.publish_action_status('REJECTED')

            return GoalResponse.REJECT

        with self.goal_lock:
            if self.goal_active:
                self.get_logger().warning(
                    'Goal rejected: another goal is active'
                )
                return GoalResponse.REJECT

            if self.robot.battery < 20.0:
                self.get_logger().warning(
                    'Goal rejected: battery below 20%'
                )
                self.publish_action_status('REJECTED')
                return GoalResponse.REJECT

            self.goal_active = True

        self.publish_action_status('MOVING')

        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Cancellation requested')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):

        request = goal_handle.request
        start_time = time.monotonic()

        feedback = MoveRobot.Feedback()

        try:
            while rclpy.ok():

                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    self.publish_action_status('CANCELLED')
                    self.publish_mqtt_status()

                    result = MoveRobot.Result()
                    result.success = False
                    result.final_x = self.robot.x
                    result.final_y = self.robot.y
                    result.battery_remaining = self.robot.battery
                    result.message = 'Movement cancelled'
                    return result

                if time.monotonic() - start_time > 60:
                    goal_handle.abort()
                    self.publish_action_status('ABORTED')
                    self.publish_mqtt_status()

                    result = MoveRobot.Result()
                    result.success = False
                    result.final_x = self.robot.x
                    result.final_y = self.robot.y
                    result.battery_remaining = self.robot.battery
                    result.message = 'Movement timed out'
                    return result

                distance = self.robot.distance_to(
                    request.target_x,
                    request.target_y
                )

                if self.robot.battery <= 0 and distance >= 0.001:
                    goal_handle.abort()
                    self.publish_action_status('ABORTED')
                    self.publish_mqtt_status()

                    result = MoveRobot.Result()
                    result.success = False
                    result.final_x = self.robot.x
                    result.final_y = self.robot.y
                    result.battery_remaining = self.robot.battery
                    result.message = 'Insufficient battery'
                    return result

                completed = self.robot.move_towards(
                    request.target_x,
                    request.target_y
                )

                state = self.robot.get_state()

                feedback.current_x = state['x']
                feedback.current_y = state['y']
                feedback.distance_remaining = self.robot.distance_to(
                    request.target_x,
                    request.target_y
                )
                feedback.battery_remaining = state['battery']

                goal_handle.publish_feedback(feedback)

                self.publish_mqtt_status()

                if completed:
                    goal_handle.succeed()
                    self.publish_action_status('COMPLETED')

                    result = MoveRobot.Result()
                    result.success = True
                    result.final_x = self.robot.x
                    result.final_y = self.robot.y
                    result.battery_remaining = self.robot.battery
                    result.message = 'Target reached successfully'
                    return result

                time.sleep(0.1)

            goal_handle.abort()
            self.publish_action_status('ABORTED')

            result = MoveRobot.Result()
            result.success = False
            result.final_x = self.robot.x
            result.final_y = self.robot.y
            result.battery_remaining = self.robot.battery
            result.message = 'ROS shutdown'
            return result

        finally:
            with self.goal_lock:
                self.goal_active = False

    def destroy_node(self):
        self.mqtt_client.loop_stop()
        self.mqtt_client.disconnect()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = MoveRobotServer()

    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    try:
        executor.spin()
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
