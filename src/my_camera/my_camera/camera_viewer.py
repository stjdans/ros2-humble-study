import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
from rclpy.qos import QoSProfile, ReliabilityPolicy


class CameraViewer(Node):
    def __init__(self):
        super().__init__('camera_viewer')
        self.qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.get_logger().info('START.....')
        self.bridge = CvBridge()
        self.sub = self.create_subscription(
            Image, 
            '/camera/image_raw', 
            self.callback, 
            self.qos
        )

    def callback(self, msg):
        try:
            
            self.get_logger().info('callback.....')
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            cv2.imshow("Camera", cv_image)
            cv2.waitKey(1)
        except Exception as e:
            self.get_logger().error(f'Error converting image: {e}')
            return
        
        
rclpy.init()
node = CameraViewer()
rclpy.spin(node)
cv2.destroyAllWindows()
rclpy.shutdown()