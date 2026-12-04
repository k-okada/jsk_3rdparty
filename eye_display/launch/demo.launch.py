from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='/dev/ttyUSB0'),
        DeclareLaunchArgument('baud', default_value='115200'),
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument('mode_right', default_value='true'),
        DeclareLaunchArgument('direction', default_value='1'),
        DeclareLaunchArgument('start_agent', default_value='true'),
        DeclareLaunchArgument('eye_asset_file', default_value=PathJoinSubstitution([
            FindPackageShare('eye_display'), 'launch', 'default.yaml'])),
        Node(
            package='micro_ros_agent', executable='micro_ros_agent',
            arguments=['serial', '--dev', LaunchConfiguration('port'),
                       '-b', LaunchConfiguration('baud')],
            output='screen', condition=IfCondition(LaunchConfiguration('start_agent'))),
        Node(
            package='eye_display', executable='publish_config.py',
            namespace=LaunchConfiguration('namespace'), output='screen',
            parameters=[{
                'eye_asset_file': LaunchConfiguration('eye_asset_file'),
                'mode_right': ParameterValue(LaunchConfiguration('mode_right'), value_type=bool),
                'direction': ParameterValue(LaunchConfiguration('direction'), value_type=int),
            }]),
    ])
