from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    launch_file = PathJoinSubstitution([FindPackageShare('eye_display'), 'launch', 'demo.launch.py'])
    actions = [
        DeclareLaunchArgument('port_right', default_value='/dev/ttyUSB0'),
        DeclareLaunchArgument('port_left', default_value='/dev/ttyUSB1'),
        DeclareLaunchArgument('baud', default_value='115200'),
        DeclareLaunchArgument('direction_right', default_value='0'),
        DeclareLaunchArgument('direction_left', default_value='1'),
        DeclareLaunchArgument('start_agent', default_value='true'),
        DeclareLaunchArgument('eye_asset_file', default_value=PathJoinSubstitution([
            FindPackageShare('eye_display'), 'launch', 'default.yaml'])),
    ]
    for side in ('right', 'left'):
        actions.append(IncludeLaunchDescription(
            PythonLaunchDescriptionSource(launch_file),
            launch_arguments={
                'namespace': side,
                'port': LaunchConfiguration('port_' + side),
                'baud': LaunchConfiguration('baud'),
                'mode_right': 'true' if side == 'right' else 'false',
                'direction': LaunchConfiguration('direction_' + side),
                'eye_asset_file': LaunchConfiguration('eye_asset_file'),
                'start_agent': LaunchConfiguration('start_agent'),
            }.items()))
    return LaunchDescription(actions)
