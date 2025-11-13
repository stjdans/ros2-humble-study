import rclpy
from rclpy.node import Node
import numpy as np
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
import tensorflow as tf
import numpy as np
from ament_index_python import get_package_share_directory
import os
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy

ACTION_MAP = {
    0: "전진 ⬆️",
    1: "우회전 ➡️",
    2: "좌회전 ⬅️",
    3: "정지 ⛔",
    4: "후진 ⬇️"
}

class InferenceNode(Node):
    def __init__(self):
        super().__init__('inference_node')

        self.get_logger().info('Inference Node has been started.')

        share_path = get_package_share_directory('deeplearning')
        model_path = os.path.join(share_path, 'model', 'keyboard_behavior_model.tflite')
        self.get_logger().info(f'Loading model from: {model_path}')
        
        try:
            self.interpreter = tf.lite.Interpreter(model_path=model_path)
            self.interpreter.allocate_tensors()
        except:
            self.get_logger().error('Failed to load the TFLite model.')
            rclpy.shutdown()
            return
        
        # LiDAR 센서용 QoS 프로파일 설정
        sensor_qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,  # 센서 데이터는 실시간성 중요
            history=HistoryPolicy.KEEP_LAST,           # 최신 데이터만 유지
            depth=1,                                   # 버퍼 크기 1 (최신 데이터만)
            durability=DurabilityPolicy.VOLATILE       # 휘발성 데이터
        )

        self.cmdvel_pub = self.create_publisher(
            Twist,
            'cmd_vel',
            10
        )

        self.lidar_sub = self.create_subscription(
            LaserScan,
            '/scan',
            self.lidar_callback,
            sensor_qos_profile
        )

        

        

    def lidar_callback(self, msg):
        self.get_logger().info('Lidar data received.')
        self.get_logger().info(f'msg.min_range: {msg.range_min}')
        self.get_logger().info(f'msg.max_range: {msg.range_max}')
        self.inference(msg.ranges)

    def inference(self, lidar_data):
        # Placeholder for inference logic
        # Replace with actual model inference code

        npdata = np.array(lidar_data, dtype=np.float32)
        npdata = npdata.reshape(1, 360, 1)  # 모델 입력 형태에 맞게 reshape

        # state = np.random.rand(1,360,1).astype(np.float32)  # 센서 입력으로 대체 가능
        state = npdata
        input_index = self.interpreter.get_input_details()[0]['index']
        output_index = self.interpreter.get_output_details()[0]['index']
        self.interpreter.set_tensor(input_index, state)
        self.interpreter.invoke()
        action_probs = self.interpreter.get_tensor(output_index)[0]
        action = np.argmax(action_probs)
        self.get_logger().info(f"예측된 행동: {action} - {ACTION_MAP[action]}")

        twist = Twist()

        if action == 0:  # 전진
            twist.linear.x = 0.1
        elif action == 1:  # 우회전
            twist.angular.z = -0.1
        elif action == 2:  # 좌회전
            twist.angular.z = 0.1
        elif action == 3:  # 정지
            pass
        elif action == 4:  # 후진
            twist.linear.x = -0.1

        self.cmdvel_pub.publish(twist)
        self.get_logger().info('Published cmd_vel command.')

def main(args=None):
    rclpy.init(args=args)
    node = InferenceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

