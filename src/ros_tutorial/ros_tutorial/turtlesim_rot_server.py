import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from turtlesim.action import RotateAbsolute
# ROS2 및 turtlesim 액션 관련 모듈 임포트

class TurtlesimRotateServer(Node):
    def __init__(self):
        super().__init__('turtlesim_rot_server')
        # Node 이름 'turtlesim_rot_server'로 초기화

        self.server = ActionServer(
            self,
            RotateAbsolute,
            '/turtle1/rotate_absolute',
            callback_group=ReentrantCallbackGroup(),
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )
        # RotateAbsolute 액션 타입, 이름 '/turtle1/rotate_absolute'으로 액션 서버 생성
        # ReentrantCallbackGroup을 사용해서 다중 쓰레드 환경에서 콜백 동시 처리 가능
        # 목표 수락, 취소 콜백과 실행 콜백 등록
        self.get_logger().info('action server started...')
    
    def goal_callback(self, goal_request):
        self.get_logger().info(f'recv goal request: {goal_request}')
        return GoalResponse.ACCEPT
        # 새로운 목표 요청 수신 시 호출, 목표를 수락함을 반환
    
    def cancel_callback(self, cancel_request):
        self.get_logger().info(f'recv cancel request: {cancel_request}')
        return CancelResponse.ACCEPT
        # 목표 취소 요청 수신 시 호출, 취소 허용을 반환
    
    async def execute_callback(self, goal_handle):
        feedback = RotateAbsolute.Feedback()
        feedback.remaining = 10.0
        # 액션 수행 중 피드백 메시지 생성, 초기 남은 시간 10초 설정

        for i in range(10):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('action canceled...')
                return RotateAbsolute.Result()
            # 취소 요청되면 실행 중단, 취소 처리 후 빈 결과 반환

            feedback.remaining -= 1
            goal_handle.publish_feedback(feedback)
            time.sleep(1)
            # 1초마다 피드백 남은 초 업데이트 후 발행
            
        goal_handle.succeed()
        self.get_logger().info('action succeed...')
        # 10초 완료 후 성공 상태로 목표 완료 처리

        res = RotateAbsolute.Result()
        res.delta = 0.0
        return res
        # 결과 메시지 생성 및 반환 (현재 delta는 0으로 설정)

def main(args=None):
    rclpy.init(args=args)
    # ROS2 초기화

    server = TurtlesimRotateServer()
    executor = MultiThreadedExecutor()
    rclpy.spin(server, executor=executor)
    # MultiThreadedExecutor로 서버 노드 스핀하여 콜백 병렬 처리

    server.destroy()
    rclpy.shutdown()
    # 종료 시 노드 제거와 rclpy 종료

if __name__ == '__main__':
    main()
    # 직접 실행 시 main 함수 호출