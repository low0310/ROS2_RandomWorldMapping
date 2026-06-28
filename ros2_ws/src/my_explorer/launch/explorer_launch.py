from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():

    # 1. Find where slam_toolbox's own launch files are installed
    slam_pkg = get_package_share_directory('slam_toolbox')

    return LaunchDescription([

        # 2. Start Gazebo with your world file
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                get_package_share_directory('ros_gz_sim'),
                '/launch/gz_sim.launch.py'
            ]),
            launch_arguments={'gz_args': '/home/cslow/GazeboWorld/aws-robomaker-bookstore-world/worlds/bookstore.world -v4 -r -s'}.items()
        ),

        # 3. Robot state publisher — reads your URDF, broadcasts TF frames
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': open('/opt/ros/humble/share/turtlebot3_description/urdf/turtlebot3_waffle.urdf').read()}]
        ),

        # # 4. slam_toolbox — subscribes to /scan, publishes /map
        # IncludeLaunchDescription(
        #     PythonLaunchDescriptionSource([
        #         slam_pkg, '/launch/online_async_launch.py'
        #     ]),
        # ),

        # 5. Your explorer node
        Node(
            package='my_explorer',
            executable='explorer',
            name='explorer_node',
            output='screen',
            # ros_arguments=['--log-level', 'DEBUG']         # print logs to terminal
        ),


        # 6. RViz to watch everything live
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
        ),


        Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'waffle',
            '-topic', '/robot_description',
            '-x', '-2.0',
            '-y', '0.0',
            '-z', '0.0'
        ],
        output='screen'
    ),

    ])