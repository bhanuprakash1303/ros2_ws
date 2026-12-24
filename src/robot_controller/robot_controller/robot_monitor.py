import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class RobotMonitor(Node):

    def __init__(self):
        super().__init__('robot_monitor')

        self.subscription = self.create_subscription(
            String,
            'robot_status',
            self.status_callback,
            10
        )

    def status_callback(self, msg):
        self.get_logger().info(f'Received: {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = RobotMonitor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
