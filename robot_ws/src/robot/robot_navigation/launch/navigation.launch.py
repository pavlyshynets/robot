import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution, PythonExpression
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare
from launch_ros.actions import Node
from launch.conditions import IfCondition

# MAP_NAME залишаємо. Навіть при slam:=True, nav2_bringup потребує 
# шлях до карти для коректної ініціалізації сервера карт.
MAP_NAME = 'playground' 

def generate_launch_description():
    # Навколишнє середовище
    depth_sensor = os.getenv('ROBOT_DEPTH_SENSOR', '')

    # Шляхи до файлів
    nav2_launch_path = PathJoinSubstitution(
        [FindPackageShare('nav2_bringup'), 'launch', 'bringup_launch.py']
    )
    rviz_config_path = PathJoinSubstitution(
        [FindPackageShare('robot_navigation'), 'rviz', 'robot_navigation.rviz']
    )
    default_map_path = PathJoinSubstitution(
        [FindPackageShare('robot_navigation'), 'maps', f'{MAP_NAME}.yaml']
    )

    # Конфігурації (YAML)
    sim_config = PathJoinSubstitution(
        [FindPackageShare('robot_navigation'), 'config', 'navigation.yaml']
    ) # navigation  navigation_sim
    hybrid_config = PathJoinSubstitution(
        [FindPackageShare('robot_navigation'), 'config', 'navigation_hybrid_a_star.yaml']
    )

    rrt_star_config = PathJoinSubstitution(
        [FindPackageShare('robot_navigation'), 'config', 'navigation_rrt_star.yaml']
    )

    # # ЛОГІКА ВИБОРУ ПЛАНЕРА:
    # # Якщо при запуску вказано planner:=hybrid, беремо hybrid_config, інакше sim_config.
    # chosen_params_file = PythonExpression([
    #     "'", hybrid_config, "' if '", LaunchConfiguration('planner'), "' == 'hybrid' else '", sim_config, "'"
    # ])

    # ЛОГІКА ВИБОРУ ПЛАНЕРА (підтримка default, hybrid, rrt):
    # Якщо planner == 'hybrid' -> беремо hybrid_config
    # Інакше, якщо planner == 'rrt' -> беремо rrt_star_config
    # В усіх інших випадках (default) -> беремо sim_config
    chosen_params_file = PythonExpression([
        "'", hybrid_config, "' if '", LaunchConfiguration('planner'), "' == 'hybrid' ",
        "else ('", rrt_star_config, "' if '", LaunchConfiguration('planner'), "' == 'rrt' ",
        "else '", sim_config, "')"
    ])

    return LaunchDescription([
        # Аргументи запуску
        DeclareLaunchArgument(
            name='sim', 
            default_value='true',
            description='Use simulation time'
        ),
        DeclareLaunchArgument(
            name='planner', 
            default_value='default',
            description='Options: default (Dijkstra/A*), hybrid (Hybrid A*), rrt (RRT*)'
        ),
        DeclareLaunchArgument(
            name='rviz', 
            default_value='true', #false
            description='Run RViz2'
        ),
        DeclareLaunchArgument(
            name='map', 
            default_value=default_map_path,
            description='Path to the map'
        ),

        # Основний запуск Nav2
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(nav2_launch_path),
            launch_arguments={
                'map': LaunchConfiguration("map"),
                'use_sim_time': LaunchConfiguration("sim"),
                'params_file': chosen_params_file,
                'slam': 'True'
            }.items()
        ),

        # Запуск RViz з коректним sim_time
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config_path],
            condition=IfCondition(LaunchConfiguration("rviz")),
            parameters=[{'use_sim_time': LaunchConfiguration("sim")}]
        )
    ])

# import os
# from launch import LaunchDescription
# from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
# from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
# from launch.launch_description_sources import PythonLaunchDescriptionSource
# from launch.conditions import IfCondition # копія
# from launch_ros.substitutions import FindPackageShare
# from launch_ros.actions import Node
# from launch.conditions import IfCondition, UnlessCondition