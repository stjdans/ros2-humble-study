import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import matplotlib.pyplot as plt
import numpy as np
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
import threading
from matplotlib.animation import FuncAnimation

class LidarScanPlot(Node):
    def __init__(self):
        super().__init__('lidar_scan_plot')
        self.get_logger().info('LidarScanPlot node has been started.')

        # 데이터 저장용 변수
        self.ranges_data = []
        self.intensities_data = []
        self.data_lock = threading.Lock()
        self.data_updated = False

        # matplotlib 설정 - 2개의 서브플롯
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(12, 10))
        
        # 첫 번째 서브플롯: 거리 데이터
        self.ax1.set_title('LiDAR Scan - Distance Data')
        self.ax1.set_xlabel('Scan Index')
        self.ax1.set_ylabel('Distance (m)')
        self.line_ranges, = self.ax1.plot([], [], 'b-', linewidth=1, label='Ranges')
        self.ax1.legend()
        
        # 두 번째 서브플롯: 강도 데이터
        self.ax2.set_title('LiDAR Scan - Intensity Data')
        self.ax2.set_xlabel('Scan Index')
        self.ax2.set_ylabel('Intensity')
        self.line_intensities, = self.ax2.plot([], [], 'r-', linewidth=1, label='Intensities')
        self.ax2.legend()
        
        plt.tight_layout()
        
        # LiDAR 센서용 QoS 프로파일
        sensor_qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            durability=DurabilityPolicy.VOLATILE
        )

        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            sensor_qos_profile
        )

        # 애니메이션 설정
        self.animation = FuncAnimation(
            self.fig, 
            self.update_plot, 
            interval=50,  # 50ms마다 업데이트
            blit=False,
            cache_frame_data=False
        )

    def scan_callback(self, msg: LaserScan):

        with self.data_lock:
            # 거리 데이터 전처리
            ranges_array = np.array(msg.ranges)
            self.get_logger().info(f'inf : {np.where(np.isinf(ranges_array))}')
            self.get_logger().info(f'nan : {np.where(np.isnan(ranges_array))}')
            ranges_array = np.where(np.isinf(ranges_array), 10.0, ranges_array)
            ranges_array = np.where(np.isnan(ranges_array), 0.0, ranges_array)
            
            # 강도 데이터 전처리
            if len(msg.intensities) > 0:
                intensities_array = np.array(msg.intensities)
                intensities_array = np.where(np.isinf(intensities_array), 0.0, intensities_array)
                intensities_array = np.where(np.isnan(intensities_array), 0.0, intensities_array)
            else:
                # 강도 데이터가 없는 경우 0으로 채움
                intensities_array = np.zeros_like(ranges_array)
            
            self.ranges_data = ranges_array
            self.intensities_data = intensities_array
            self.data_updated = True
            
        self.get_logger().info(f'Received {len(msg.ranges)} scan points, {len(msg.intensities)} intensities', 
                             throttle_duration_sec=2.0)

    def update_plot(self, frame):
        """애니메이션 업데이트 함수"""
        with self.data_lock:
            if not self.data_updated or len(self.ranges_data) == 0:
                return
            
            # 거리 데이터 플롯 업데이트
            self.line_ranges.set_data(range(len(self.ranges_data)), self.ranges_data)
            self.ax1.set_xlim(0, len(self.ranges_data))
            self.ax1.set_ylim(0, max(10, np.max(self.ranges_data) * 1.1))
            self.ax1.grid(True)
            
            # 강도 데이터 플롯 업데이트
            if len(self.intensities_data) > 0:
                self.line_intensities.set_data(range(len(self.intensities_data)), self.intensities_data)
                self.ax2.set_xlim(0, len(self.intensities_data))
                
                # 강도 데이터의 범위에 따라 y축 조정
                if np.max(self.intensities_data) > 0:
                    self.ax2.set_ylim(0, np.max(self.intensities_data) * 1.1)
                else:
                    self.ax2.set_ylim(0, 1)  # 기본값
                
                self.ax2.grid(True)
            
            self.data_updated = False

    def start_plot(self):
        """플롯 시작"""
        plt.show()

def run_ros_node(node):
    """별도 스레드에서 ROS 노드 실행"""
    rclpy.spin(node)

def main():
    rclpy.init()
    try:
        lidar_scan_plot_node = LidarScanPlot()

        # ROS 노드를 별도 스레드에서 실행
        ros_thread = threading.Thread(target=run_ros_node, args=(lidar_scan_plot_node,), daemon=True)
        ros_thread.start()
        
        # 메인 스레드에서 matplotlib 실행
        lidar_scan_plot_node.start_plot()

    except KeyboardInterrupt:
        print("Shutting down...")
    finally:
        if 'lidar_scan_plot_node' in locals():
            lidar_scan_plot_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()