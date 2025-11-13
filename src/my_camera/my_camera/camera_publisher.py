import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import os


class CameraPublisher(Node):
    def __init__(self):
        super().__init__('camera_publisher')

        self.publisher = self.create_publisher(Image, '/image_raw', 10)

        self.cap = cv2.VideoCapture(1)
        self.cv_bridge = CvBridge()

        # 파라미터 선언 (MJPG에 적합한 기본값)
        self.declare_parameter('width', 320)
        self.width = self.get_parameter('width').value
        self.declare_parameter('height', 240)
        self.height = self.get_parameter('height').value
        self.declare_parameter('camera_device', 0)
        self.camera_device = self.get_parameter('camera_device').value
        self.declare_parameter('frame_rate', 30)
        self.frame_rate = self.get_parameter('frame_rate').value


        time_period = 1 / self.frame_rate
        self.timer = self.create_timer(time_period, self.time_callback)

    def time_callback(self):
        ret, frame = self.cap.read()
        if not ret:
            self.get_logger().info(f'Video Not open.')
            return
        
        # 프레임 유효성 검사
        if frame is None or frame.size == 0:
            self.get_logger().warn('Invalid frame received')
            return
            
        # 프레임 크기 확인
        if frame.shape[0] == 0 or frame.shape[1] == 0:
            self.get_logger().warn('Empty frame dimensions')
            return
        
        # frame = cv2.resize(frame, (self.width, self.height))
        img = self.cv_bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        self.publisher.publish(img)
        cv2.waitKey(1)
        

def main():
    rclpy.init()
    node = CameraPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()