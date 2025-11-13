import rclpy
import math
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

class CircleMove(Node):
    def __init__(self):
        super().__init__('circle_move')
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)

        # 반지름
        self.r = 0.1
        self.time = 3.0
        self.start_angle = None
        self.current_angle = 0.0
        self.total_rotation = None
        self.count = 0
        
        self.timer = self.create_timer(0.1, self.move_in_circle)

    def move_in_circle(self):
        twist = Twist()
        twist.linear.x = (2 * math.pi ) / self.time * self.r  # 원주 속도
        twist.angular.z = (2 * math.pi) / self.time  # 각속도
        self.cmd_vel_pub.publish(twist)

    def odom_callback(self, msg):
        position = msg.pose.pose.position
        orientation = msg.pose.pose.orientation

        # 쿼터니언을 오일러 각도로 변환
        siny_cosp = 2 * (orientation.w * orientation.z + orientation.x * orientation.y)
        cosy_cosp = 1 - 2 * (orientation.y * orientation.y + orientation.z * orientation.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        self.get_logger().info(f'Current Yaw: {yaw:.2f} degrees')

        if self.start_angle is None:
            self.start_angle = yaw

           # 누적 회전 각도 계산
        if self.total_rotation is None:
            self.total_rotation = 0.0
            self.prev_angle = yaw
        
        delta = yaw - self.prev_angle
        # wrap around 처리
        if delta > math.pi:
            delta -= 2 * math.pi
        elif delta < -math.pi:
            delta += 2 * math.pi
        
        self.total_rotation += abs(delta)
        self.prev_angle = yaw
        
        # 360도(2π) 회전 완료 시 정지
        if self.total_rotation >= 2 * math.pi:
            self.get_logger().info('Circle completed!')
            self.total_rotation = None
            
            self.r += 0.1  # 반지름 증가
            self.time += 2  # 시간 증가
            self.count += 1
        
        if self.count >= 3:
            self.get_logger().info('Completed 3 circles. Stopping the robot.')
            twist = Twist()
            self.cmd_vel_pub.publish(twist)  # 정지 명령
            rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    circle_move = CircleMove()
    rclpy.spin(circle_move)
    circle_move.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
