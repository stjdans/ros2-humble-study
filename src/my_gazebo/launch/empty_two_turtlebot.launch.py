import launch 
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os
from launch_ros.actions import Node
from gazebo_msgs.srv import SpawnEntity
from launch.substitutions import Command

def generate_launch_description():
    turtlebot3_gazebo_dir = os.path.join(get_package_share_directory('turtlebot3_gazebo'))
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    
    TURTLEBOT3_MODEL = os.environ['TURTLEBOT3_MODEL']
    model_folder = 'turtlebot3_' + TURTLEBOT3_MODEL
    urdf_path = os.path.join(
        turtlebot3_gazebo_dir,
        'models',
        model_folder,
        'model.sdf'
    )

    use_sim_time = LaunchConfiguration(
        'use_sim_time',
        default='true'
    )

    # x_pose = '1.0'
    # y_pose = '0.0'

    empty_gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(turtlebot3_gazebo_dir, 'launch', 'empty_world.launch.py')
        )
    )

    # turtlebot2_node = Node(
    #     package='gazebo_ros',
    #     executable='spawn_entity.py',
    #     arguments=[
    #         '-entity', 'turtlebot2',
    #         '-file', urdf_path,
    #         '-x', x_pose,
    #         '-y', y_pose,
    #         '-z', '0.01'
    #     ],
    #     output='screen',
    # )


        # 파일 내용 읽기
    def read_file_content(file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                return content
        except FileNotFoundError:
            print(f"파일을 찾을 수 없습니다: {file_path}")
            return ""
        except Exception as e:
            print(f"파일 읽기 오류: {e}")
            return ""
        
       # SDF 파일 내용 읽기
    sdf_content = read_file_content(urdf_path)
    # XML 특수문자 이스케이프 처리
    sdf_content_escaped = sdf_content.replace('"', '\\"').replace('\n', '\\n').replace('\r', '')
    
    service_cmd = ExecuteProcess(
        cmd=['ros2', 'service', 'call', 
             '/spawn_entity', 
             'gazebo_msgs/srv/SpawnEntity',
             '{name: robot2, reference_frame: map, robot_namespace: robot2 ,xml: "' + sdf_content_escaped + '", initial_pose: {position: {x: 0.0, y: 1.0, z: 0.01}}}',
             ],
        output='screen',
    )

    spawn_turtlebot2_cmd = TimerAction(
        period=5.0,
        actions=[service_cmd]
    )


    ld = LaunchDescription()

    ld.add_action(empty_gazebo_cmd)
    ld.add_action(spawn_turtlebot2_cmd)

    return ld
