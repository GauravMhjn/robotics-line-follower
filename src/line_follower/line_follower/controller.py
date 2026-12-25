import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64MultiArray
from .model import clamp, error


class Controller(Node):
    def __init__(self):
        super().__init__('line_controller')
        for name, value in [('speed', 0.35), ('kp', 1.8), ('kd', 0.12), ('max_turn', 2.5)]:
            self.declare_parameter(name, value)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.sub = self.create_subscription(Float64MultiArray, '/line_sensors', self.receive, 10)
        self.previous = self.last = None
        self.timer = self.create_timer(0.1, self.watchdog)

    def value(self, name):
        return self.get_parameter(name).value

    def receive(self, msg):
        now = self.get_clock().now()
        e = error(msg.data)
        cmd = Twist()
        if e is not None:
            dt = (now - self.last).nanoseconds / 1e9 if self.last else 0
            d = (e - self.previous) / dt if self.previous is not None and dt > 0 else 0
            limit = abs(self.value('max_turn'))
            cmd.angular.z = clamp(self.value('kp')*e + self.value('kd')*d, -limit, limit)
            cmd.linear.x = max(0.0, self.value('speed')) / (1 + 0.35*abs(e))
        self.previous = e
        self.last = now
        self.pub.publish(cmd)

    def watchdog(self):
        if self.last is None or (self.get_clock().now() - self.last).nanoseconds > 500000000:
            self.previous = None
            self.pub.publish(Twist())


def main(args=None):
    rclpy.init(args=args)
    node = Controller()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.pub.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()
