import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    config = os.path.join(
        get_package_share_directory('my_first_package'),'config', 'bouncer.yaml'
    )

    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim'),

        # turtle1: your wall bouncer
        Node(package='my_first_package', executable='wall_bouncer', name='wall_bouncer', parameters=[config, {'drive_speed': 2.0}]),

        # one broadcaster per turtle: same code, different parameter
        Node(package='my_first_package', executable='turtle_tf_broadcaster', name='broadcaster_turtle1', parameters=[{'turtlename':'turtle1'}]),
        Node(package='my_first_package', executable='turtle_tf_broadcaster', name='broadcaster_turtle2', parameters=[{'turtlename':'turtle2'}]),

        # the carrot: 1.5 m behind turtle1
        Node(package='tf2_ros', executable='static_transform_publisher', name='carrot_publisher', arguments=['--x', '-1.5', '--y', '0.0', '--z', '0.0', '--frame-id', 'turtle1', '--child-frame-id', 'carrot']),

        # turtle2: the chaser
        # Node(package='my_first_package', executable='turtle_follower',name='turtle_follower',output='screen'),

        # follower now chases the carrot instead of turtle1
        Node(package='my_first_package', executable='turtle_follower',name='turtle_follower',output='screen', parameters=[{'target_frame':'carrot'}])
    ])