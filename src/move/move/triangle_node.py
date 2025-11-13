import rclpy
from rclpy.node import Node
import math
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

class TriangleMove(Node):
    def __init__(self):
        super().__init__('triangle_move')
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        self.side_length = 0.5  # 삼각형 한 변의 길이
        self.move_time = 2.0    # 직선 이동 시간
        self.turn_time = 1.0    # 회전 시간
        self.state = 'move'     # 현재 상태: 'move' 또는 'turn'
        self.start_time = self.get_clock().now()
        self.angle_turned = 0.0
        self.count = 0

        self.timer = self.create_timer(0.1, self.move_in_triangle)  

    def move_in_triangle(self):
        twist = Twist()
        current_time = self.get_clock().now()
        elapsed_time = (current_time - self.start_time).nanoseconds / 1e9

        if self.state == 'move':
            if elapsed_time < self.move_time:
                twist.linear.x = self.side_length / self.move_time
            else:
                twist.linear.x = 0.0
                self.state = 'turn'
                self.start_time = current_time
        elif self.state == 'turn':
            if elapsed_time < self.turn_time:
                twist.angular.z = (2 * math.pi / 3) / self.turn_time
            else:
                twist.angular.z = 0.0
                self.state = 'move'
                self.start_time = current_time
                self.count += 1

        self.cmd_vel_pub.publish(twist)

        if self.count >= 3:
            self.get_logger().info('Triangle completed!')
            twist = Twist()
            self.cmd_vel_pub.publish(twist)  # 정지 명령

    def odom_callback(self, msg):
        position = msg.pose.pose.position
        orientation = msg.pose.pose.orientation

        # 쿼터니언을 오일러 각도로 변환
        siny_cosp = 2 * (orientation.w * orientation.z + orientation.x * orientation.y)
        cosy_cosp = 1 - 2 * (orientation.y * orientation.y + orientation.z * orientation.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        self.get_logger().info(f'Current Yaw: {yaw:.2f} degrees')   

def main(args=None):
    rclpy.init(args=args)
    triangle_move = TriangleMove()
    rclpy.spin(triangle_move)
    triangle_move.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()