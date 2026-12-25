import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Point
from std_msgs.msg import Float64MultiArray
from nav_msgs.msg import Odometry
from visualization_msgs.msg import Marker, MarkerArray
from .model import advance, sensors, track_y, clamp


class Simulator(Node):
    def __init__(self):
        super().__init__('line_simulator')
        self.x = self.y = self.heading = 0.0
        self.speed = self.turn = 0.0
        self.command_time = None
        self.tick_time = self.get_clock().now()
        self.sub = self.create_subscription(Twist, '/cmd_vel', self.command, 10)
        self.sensor_pub = self.create_publisher(Float64MultiArray, '/line_sensors', 10)
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.marker_pub = self.create_publisher(MarkerArray, '/visualization', 10)
        self.timer = self.create_timer(0.02, self.tick)

    def command(self, msg):
        self.speed = clamp(msg.linear.x, -1, 1)
        self.turn = clamp(msg.angular.z, -3, 3)
        self.command_time = self.get_clock().now()

    def tick(self):
        now = self.get_clock().now()
        dt = clamp((now - self.tick_time).nanoseconds / 1e9, 0, 0.1)
        self.tick_time = now
        active = self.command_time is not None and (now - self.command_time).nanoseconds < 500000000
        v, w = (self.speed, self.turn) if active else (0.0, 0.0)
        self.x, self.y, self.heading = advance(self.x, self.y, self.heading, v, w, dt)
        self.sensor_pub.publish(Float64MultiArray(data=sensors(self.x, self.y, self.heading)))
        odom = Odometry()
        odom.header.stamp = now.to_msg()
        odom.header.frame_id = 'map'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation.z = math.sin(self.heading/2)
        odom.pose.pose.orientation.w = math.cos(self.heading/2)
        odom.twist.twist.linear.x = v
        odom.twist.twist.angular.z = w
        self.odom_pub.publish(odom)
        track = Marker()
        track.header = odom.header
        track.ns, track.id = 'track', 0
        track.type = Marker.LINE_STRIP
        track.pose.orientation.w = 1.0
        track.scale.x = 0.04
        track.color.r = track.color.g = track.color.b = 0.15
        track.color.a = 1.0
        start = math.floor(self.x / 5)*5 - 10
        track.points = [Point(x=start+i*0.05, y=track_y(start+i*0.05)) for i in range(601)]
        robot = Marker()
        robot.header = odom.header
        robot.ns, robot.id = 'robot', 1
        robot.type = Marker.ARROW
        robot.pose = odom.pose.pose
        robot.scale.x, robot.scale.y, robot.scale.z = 0.2, 0.1, 0.1
        robot.color.b, robot.color.g, robot.color.a = 1.0, 0.5, 1.0
        self.marker_pub.publish(MarkerArray(markers=[track, robot]))


def main(args=None):
    rclpy.init(args=args)
    node = Simulator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
