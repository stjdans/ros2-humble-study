from tkinter import NO
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan

import numpy as np
import time
import threading
import sys, termios, tty, select
from datetime import datetime

# -----------------------------------------
# 🔹 키 입력 → 숫자 매핑
# -----------------------------------------
KEY_MAP = {
    "w": 0, "8": 0, "up": 0,        # 전진 ⬆️
    "d": 1, "6": 1, "right": 1,    # 우회전 ➡️
    "a": 2, "4": 2, "left": 2,     # 좌회전 ⬅️
    "s": 3, "2": 3, "stop": 3      # 정지 ⬇️
}

ACTION_MAP = {
    0: "전진 ⬆️",
    1: "우회전 ➡️",
    2: "좌회전 ⬅️",
    3: "정지 ⬇️"
}
# -----------------------------------------
# 🔹 센서 시뮬레이션 함수 (나중에 실제 센서로 교체 가능)
# -----------------------------------------
def get_state():
    return np.random.rand(360, 1)


# -----------------------------------------
# 🔹 데이터 수집
# -----------------------------------------
DATA = []
running = True


class LogTelopNode(Node):
    def __init__(self):
        super().__init__('telop_node')
        self.get_logger().info('TelopNode has been started.')

        self.cmd_vel_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )
    
def get_key():
    if select.select([sys.stdin], [], [], 0)[0]:
        ch1 = sys.stdin.read(1)
        if ch1 == '\x1b':  # ESC
            ch2 = sys.stdin.read(1)
            if ch2 != '[':
                return None
            ch3 = sys.stdin.read(1)
            return {
                'A': 'up',
                'B': 'stop',
                'C': 'right',
                'D': 'left',
            }.get(ch3, None)
        return ch1
    return None

def keyboard_loop(node):
    key = get_key()
    if key is None:
        return

    if key in ["\x03", "\x04", "q"]:
        node.get_logger().info("🛑 수집 종료 (Q/Ctrl+C)")
        rclpy.shutdown()
        return

    mapped_key = key.lower() if len(key) == 1 else key
    print("mapped_key: ", mapped_key)
    if mapped_key in KEY_MAP:
        action = KEY_MAP[mapped_key]

        twist = Twist()
        if action == 0:
            twist.linear.x = 0.2
        elif action == 1:
            twist.angular.z = -0.2
        elif action == 2:
            twist.angular.z = 0.2
        elif action == 3:
            twist.linear.x = 0.0

        node.direct = action
        node.cmd_vel_pub.publish(twist)
    else:
        node.get_logger().warning(f"🚫 잘못된 키: {mapped_key}")    


def main(args=None):
    global running
    print("start telop node")
    rclpy.init(args=args)
    node = LogTelopNode()
    
    node_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    node_thread.start()

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    tty.setraw(fd)

    try:
        while running and rclpy.ok():
            keyboard_loop(node)
            time.sleep(0.1)

    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)        
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()