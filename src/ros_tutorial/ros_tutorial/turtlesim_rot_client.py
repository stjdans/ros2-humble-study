# 파이썬 인터프리터를 지정하는 shebang 라인

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from turtlesim.action import RotateAbsolute
# 필요한 ROS2 Python 모듈과 turtlesim의 RotateAbsolute 액션 인터페이스를 임포트

class TurtlesimRotateClient(Node):
    def __init__(self):
        super().__init__('turtlesim_rot_client')
        # Node 이름을 'turtlesim_rot_client'로 초기화

        self.client = ActionClient(self, RotateAbsolute, '/turtle1/rotate_absolute')
        # RotateAbsolute 액션 타입으로 '/turtle1/rotate_absolute' 액션 클라이언트를 생성
        self.get_logger().info('action client started...')
    
    def send_goal(self, theta):
        goal_req = RotateAbsolute.Goal()
        goal_req.theta = theta
        # 목표 메시지 생성 후 theta 값 할당

        if self.client.wait_for_server(10) is False:
            self.get_logger().info('service not available...')
            return
        # 액션 서버가 10초 내에 준비되지 않으면 리턴

        goal_future = self.client.send_goal_async(goal_req, feedback_callback=self.feedback_callback)
        goal_future.add_done_callback(self.goal_callback)
        # 비동기 방식으로 목표 전송, 피드백 콜백 등록, 완료 콜백 등록
    
    def goal_callback(self, future):
        self.goal_handle = future.result()
        # 목표 요청이 수락되었는지 확인하기 위해 future 결과(GoalHandle) 저장

        if not self.goal_handle.accepted:
            self.get_logger().info('gole rejected...')
            return
        # 목표가 거부되었으면 로그 출력 후 반환

        self.get_logger().info('gole accepted...')
        goal_future = self.goal_handle.get_result_async()
        goal_future.add_done_callback(self.result_callback)
        # 목표가 승인되면 결과를 비동기적으로 기다리고 완료 콜백 등록
        
        # cancel test
        # self.timer= self.create_timer(1.0, self.timer_callback)
        # (주석) 목표 취소 테스트용 타이머 생성 가능
    
    def feedback_callback(self, msg):
        feedback = msg.feedback
        self.get_logger().info(f'recv feedback: {feedback.remaining}')
        # 액션 서버로부터 피드백(진행 상황) 수신 시 로그 출력

    def result_callback(self, future):
        result_handle = future.result()
        res = result_handle.result
        self.get_logger().info(f'recv result: {res.delta}')
        # 액션 결과 수신 시 delta(회전 각도) 값을 로그 출력

        self.destroy_node()
        rclpy.shutdown()
        # 처리 완료 후 노드 파괴 및 rclpy 종료
    
    def timer_callback(self):
        self.get_logger().info(f'canceling goal...')
        # 타이머 콜백 정의 (목표 취소 시도 시)

        cancel_future = self.goal_handle.cancel_goal_async()
        cancel_future.add_done_callback(self.cancel_callback)
        # 목표 취소 비동기 요청 및 완료 콜백 등록
        # stop timer
        self.timer.cancel()
        # 타이머 중지
    
    def cancel_callback(self, future):
        result_handle = future.result()
        if len(result_handle.goals_canceling) > 0:
            self.get_logger().info('canceling goal success...')
        else:
            self.get_logger().info('canceling goal fail...')
        # 목표 취소 성공 또는 실패 여부 로그

        self.destroy_node()
        rclpy.shutdown()
        # 노드 파괴 및 rclpy 종료

def main(args=None):
    rclpy.init(args=args)
    # ROS2 Python 라이브러리 초기화

    client = TurtlesimRotateClient()
    client.send_goal(3.14)
    # 클라이언트 노드 생성 후 목표(3.14 라디안) 전송

    rclpy.spin(client)
    # 이벤트 루프 돌면서 콜백 처리

if __name__ == '__main__':
    main()
    # 스크립트 직접 실행 시 main 함수 호출