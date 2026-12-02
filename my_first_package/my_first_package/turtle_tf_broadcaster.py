import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose
from tf2_ros import TransformBroadcaster

class TurtleTfBroadcaster(Node):
    def __init__(self):
        super().__init__('turtle_tf_broadcaster')
        self.declare_parameter('turtlename', 'turtle1')
        self.turtlename = self.get_parameter('turtlename').value
        self.br = TransformBroadcaster(self)
        self.sub = self.create_subscription(
            Pose, f'{self.turtlename}/pose', self.on_pose, 10
        )
        self.get_logger().info(f'Broadcasting world -> {self.turtlename}')

    def on_pose(self, msg: Pose):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()    # When this was true
        t.header.frame_id = 'world'                         # parent
        t.child_frame_id = self.turtlename                  # child

        # position
        t.transform.translation.x = msg.x
        t.transform.translation.y = msg.y
        t.transform.translation.z = 0.0


        #rotation
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = math.sin(msg.theta / 2.0)
        t.transform.rotation.w = math.cos(msg.theta / 2.0)

        self.br.sendTransform(t)
        
def main(args = None):
    rclpy.init(args=args)
    node = TurtleTfBroadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()