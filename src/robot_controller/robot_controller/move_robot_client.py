import sys
import rclpy

from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions

from robot_interfaces.action import MoveRobot


class MoveRobotClient(Node):

    def __init__(self):
        super().__init__('move_robot_client')

        self.action_client = ActionClient(
            self, MoveRobot, 'move_robot'
        )

        self.goal_handle = None
        self.finished = False

    def send_goal(self, x, y):
        self.action_client.wait_for_server()

        goal = MoveRobot.Goal()
        goal.target_x = x
        goal.target_y = y

        self.get_logger().info(f'Sending goal: X={x}, Y={y}')

        future = self.action_client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )
        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        self.goal_handle = future.result()

        if not self.goal_handle.accepted:
            self.get_logger().warning('Goal rejected!')
            self.finished = True
            return

        self.get_logger().info('Goal accepted!')

        future = self.goal_handle.get_result_async()
        future.add_done_callback(self.result_callback)

    def feedback_callback(self, feedback_msg):
        feedback = feedback_msg.feedback

        self.get_logger().info(
            f'Position: ({feedback.current_x:.2f}, '
            f'{feedback.current_y:.2f}) | '
            f'Distance remaining: {feedback.distance_remaining:.2f} | '
            f'Battery: {feedback.battery_remaining:.2f}%'
        )

    def cancel_goal(self):
        if self.goal_handle is not None:
            self.get_logger().info('Sending cancellation request...')
            future = self.goal_handle.cancel_goal_async()
            future.add_done_callback(self.cancel_response_callback)
        else:
            self.get_logger().warning('No active goal to cancel!')
            self.finished = True

    def cancel_response_callback(self, future):
        response = future.result()

        if response.goals_canceling:
            self.get_logger().info('Cancellation accepted by server')
        else:
            self.get_logger().warning('Cancellation was not accepted')

    def result_callback(self, future):
        result = future.result().result

        self.get_logger().info(
            f'Result: {result.message} | '
            f'Final position: ({result.final_x:.2f}, '
            f'{result.final_y:.2f}) | '
            f'Battery: {result.battery_remaining:.2f}%'
        )

        self.finished = True


def main(args=None):
    rclpy.init(
        args=args,
        signal_handler_options=SignalHandlerOptions.NO
    )

    node = MoveRobotClient()

    target_x = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
    target_y = float(sys.argv[2]) if len(sys.argv) > 2 else 3.0

    node.send_goal(target_x, target_y)

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.cancel_goal()

        while rclpy.ok() and not node.finished:
            rclpy.spin_once(node, timeout_sec=0.1)

    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
