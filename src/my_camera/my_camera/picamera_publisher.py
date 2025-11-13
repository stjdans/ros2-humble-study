import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import os
from picamera2 import Picamera2
from rcl_interfaces.msg import SetParametersResult


class PiCameraPublisher(Node):
    def __init__(self):
        super().__init__('picamera_publisher')
        self.get_logger().info('PiCamera Publisher Start.....')

        self.publisher = self.create_publisher(Image, '/image_raw', 10)

        self.picam2 = Picamera2()
        self.picam2.start() 

        self.get_logger().info('PiCamera Start.....')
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

        self.get_logger().info(f'width: {self.width}, height: {self.height}, '
                               f'camera_device: {self.camera_device}, frame_rate: {self.frame_rate}')   

        self.add_on_set_parameters_callback(self.param_callback)

        time_period = 1 / self.frame_rate
        self.timer = self.create_timer(time_period, self.time_callback)

    def param_callback(self, params):
        for param in params:
            if param.name == 'width':
                self.width = param.value
            elif param.name == 'height':
                self.height = param.value
            elif param.name == 'camera_device':
                self.camera_device = param.value
            elif param.name == 'frame_rate':
                self.frame_rate = param.value
                time_period = 1 / self.frame_rate
                self.timer.cancel()
                self.timer = self.create_timer(time_period, self.time_callback)

        self.get_logger().info(f'Updated parameters - width: {self.width}, height: {self.height}, '
                               f'camera_device: {self.camera_device}, frame_rate: {self.frame_rate}')   
        return SetParametersResult(successful=True)

    def time_callback(self):
        frame = self.picam2.capture_array()
        frame = cv2.resize(frame, (self.width, self.height))
        # rgba to bgr
        frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)

        img = self.cv_bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        self.publisher.publish(img)
        cv2.waitKey(1)
        

def main():
    rclpy.init()
    node = PiCameraPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()