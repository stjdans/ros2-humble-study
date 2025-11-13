import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3

class TurtlesimCircleSubscriber(Node):
    def __init__(self):
        super().__init__('turtlesim_echo')

        self.subscriber = self.create_subscription(Twist, '/turtle1/cmd_vel',
                                                   self.topic_callback, 10)  

    def topic_callback(self, msg):
        #self.get_logger().info(f'recv mes: {msg}')
        linear_x = msg.linear.x
        linear_y = msg.linear.y
        linear_z = msg.linear.z
        angular_x = msg.angular.x
        angular_y = msg.angular.y
        angular_z = msg.angular.z

        self.get_logger().info(f'Received message: '
                                f'Linear - x: {linear_x}, y: {linear_y}, z: {linear_z}, '
                                f'Angular - x: {angular_x}, y: {angular_y}, z: {angular_z}')
        # self.get_logger().info(f'recv mes: {msg}')


def main(args=None):
    rclpy.init(args=args)

    subscriber = TurtlesimCircleSubscriber()
    rclpy.spin(subscriber) 

    subscriber.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()