import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from nav_msgs.msg import Odometry

class ScanLog(Node):
    def __init__(self):
        super().__init__('scan_log')
        self.get_logger().info('ScanLog node has been started.')

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            qos_profile
        )

        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

    def scan_callback(self, msg: LaserScan):
        self.get_logger().info('Received LaserScan data:')
        self.get_logger().info(f'Angle Min: {msg.angle_min}')
        self.get_logger().info(f'Angle Max: {msg.angle_max}')
        self.get_logger().info(f'range_max: {msg.range_max}')
        self.get_logger().info(f'range_min: {msg.range_min}')
        self.get_logger().info(f'Ranges len : {len(msg.ranges)}')
        self.get_logger().info(f'intensities len : {len(msg.intensities)}')
        
    def odom_callback(self, msg: Odometry):
        linear = msg.twist.twist.linear
        angular = msg.twist.twist.angular
        self.get_logger().info(f'linear x : {linear.x:.2f}, y: {linear.y:.2f}')
        self.get_logger().info(f'angular z: {angular.z:.2f}')


def main():
    rclpy.init()
    scan_log_node = ScanLog()
    rclpy.spin(scan_log_node)
    scan_log_node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

        