import rclpy
from rclpy.node import Node
from std_srvs.srv import SetBool


class RobotService(Node):

    def __init__(self):
        super().__init__('robot_service')
        self.robot_active = False

        self.service = self.create_service(
            SetBool,
            'robot_control',
            self.control_callback
        )

    def control_callback(self, request, response):
        self.robot_active = request.data

        if self.robot_active:
            response.success = True
            response.message = 'Robot started!'
        else:
            response.success = True
            response.message = 'Robot stopped!'

        self.get_logger().info(response.message)
        return response


def main(args=None):
    rclpy.init(args=args)
    node = RobotService()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
