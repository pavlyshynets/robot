
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    sensors_launch_path = PathJoinSubstitution(
        [FindPackageShare('robot_bringup'), 'launch', 'sensors.launch.py']
    )

    description_launch_path = PathJoinSubstitution(
        [FindPackageShare('robot_description'), 'launch', 'description.launch.py']
    )

    return LaunchDescription([
        Node(
            package='sphero_rvr',
            executable='sphero_node',
            name='sphero_node',
            output='screen'
        ),
        Node(
            package='raspicam2',
            executable='raspicam2_node',
            name='raspicam2',
            output='screen'
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(description_launch_path)
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(sensors_launch_path),
        )
    ])