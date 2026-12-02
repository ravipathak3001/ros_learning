import math
import rclpy
from rclpy.node import Node
from rclpy.time import Time
from geometry_msgs.msg import Twist
from turtlesim.srv import Spawn
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

class TurtleFollower(Node):
    def __init__(self):
        super().__init__('turtle_follower')
        self.declare_parameter('target_frame', 'turtle1')
        self.declare_parameter('k_turn', 4.0)
        self.declare_parameter('k_farward', 1.0)

        # TF: buffer stores transforms, listeners fills it in the background
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

        self.pub = self.create_publisher(Twist, 'turtle2/cmd_vel', 10)

        # spawn turtle2 (async, like lesson4)
        self.spawned =False
        self.spawn_cli = self.create_client(Spawn, 'spawn')
        if self.spawn_cli.wait_for_service(timeout_sec=5.0):
            req=Spawn.Request()
            req.x, req.y, req.theta, req.name = 1.0, 1.0, 0.0, 'turtle2'
            self.spawn_cli.call_async(req).add_done_callback(self.on_spawned)
        else:
            self.get_logger().error('Spawn servcie not available')
        self.timer = self.create_timer(0.1, self.tick)

    def on_spawned(self, future):
        try:
            future.result()
            self.get_logger().info('Spawned turtle2')
        except Exception:
            self.get_logger().warn('Spawn failed (turtle2 propably exists already)')
        self.spawned = True

    def tick(self):
        if not self.spawned:
            return
        target = self.get_parameter('target_frame').value
        try:
            t=self.tf_buffer.lookup_transform('turtle2', target, Time())
        except TransformException as ex:
            self.get_logger().info(f'Waiting for transform: {ex}', throttle_duration_sec=2.0)
            return

        # target position as seen from turtle2: x = ahead, y = to the left
        x = t.transform.translation.x
        y = t.transform.translation.y
        cmd = Twist()
        cmd.angular.z = self.get_parameter('k_turn').value*math.atan2(y, x)
        cmd.linear.x = self.get_parameter('k_farward').value*(math.hypot(x,y)-1.0) # when we want the turtle2 stops before reaching turtle1, we can change the 1.0 to a smaller value
        self.pub.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = TurtleFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()