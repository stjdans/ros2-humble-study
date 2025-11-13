from tkinter import NO
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan

import numpy as np
import time
import threading
from pynput import keyboard

# -----------------------------------------
# 🔹 키 입력 → 숫자 매핑
# -----------------------------------------
KEY_MAP = {
    "w": 0, "8": 0, "up": 0,        # 전진 ⬆️
    "d": 1, "6": 1, "right": 1,    # 우회전 ➡️
    "a": 2, "4": 2, "left": 2,     # 좌회전 ⬅️
    "s": 3, "2": 3, "stop": 3      # 후진 ⬇️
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
        super().__init__('log_telop_node')
        self.get_logger().info('LogTelopNode has been started.')

        self.cmd_vel_pub = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )

        self.lidar_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            10
        )


        self.direct = None

    def lidar_callback(self, msg: LaserScan):
        self.current_lidar = msg
        self.get_logger().info(f'Received lidar data: {msg.ranges[80: 100]}')
        

def on_press(key):
    global running

    try:
        k = key.char.lower()
        if k in KEY_MAP:
            action = KEY_MAP[k]
            DATA.append((get_state(), action))  # ← 여기서 이미 숫자로 저장
            print(f"{ACTION_MAP[action]} ({k}) 저장")
        elif k == 'q':
            running = False
            print("🛑 수집 종료 (Q 입력)")
            return False
    except AttributeError:
        pass

def on_release(key):
    pass

def main(args=None):
    global running
    print("start log telop node")
    rclpy.init(args=args)
    node = LogTelopNode()
    
    node_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
    node_thread.start()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        while running and rclpy.ok():
            print("running: ", running)
            time.sleep(0.1)

        if listener.is_alive():
            listener.stop()




    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()