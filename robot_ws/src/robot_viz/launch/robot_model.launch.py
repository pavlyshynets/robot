import os
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.actions import DeclareLaunchArgument


def generate_launch_description():
    rviz_config_path = PathJoinSubstitution(
        [FindPackageShare('robot_viz'), 'rviz', 'description.rviz']
    )

    return LaunchDescription([
        # Додаємо аргумент
        DeclareLaunchArgument('sim', default_value='true'),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_path],
            # ПЕРЕДАЄМО ПАРАМЕТР ТУТ:
            parameters=[{'use_sim_time': LaunchConfiguration('sim')}]
        )
    ])