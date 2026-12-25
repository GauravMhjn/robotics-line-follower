from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from pathlib import Path


def generate_launch_description():
    config = Path(get_package_share_directory('line_follower')) / 'config' / 'controller.yaml'
    return LaunchDescription([
        Node(package='line_follower', executable='simulator', output='screen'),
        Node(package='line_follower', executable='controller', output='screen', parameters=[str(config)]),
    ])
