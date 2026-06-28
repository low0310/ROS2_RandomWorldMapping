import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ExplorerNode(Node):
    def __init__(self):
        super().__init__('explorer_node')
        self.latest_scan = None

        self.scan_sub = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 1)
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.1, self.control_loop)

    def clean(self, beams):
        return [r for r in beams if not math.isnan(r) and not math.isinf(r)]

    def scan_callback(self, msg):
        ranges = msg.ranges
        n = len(ranges)
        degree30_n = n//12

        angle = 30

        # robot 0 degree in x direction, hence will split into 2 0-60 and 300-360
        back_1 = min(self.clean(ranges[0 : angle]), default=999.0)
        back_2 = min(self.clean(ranges[360-angle : 360]), default=999.0)
        self.front = min(back_1, back_2)

        
        self.left = min(self.clean(ranges[90-angle : 90+angle]), default=999.0)

        self.back = min(self.clean(ranges[180-angle : 180+angle]), default=999.0)

        self.right = min(self.clean(ranges[270-angle : 270+angle]), default=999.0)

        self.latest_scan = msg



    def control_loop(self):
        if self.latest_scan is None:
            return

        cmd = Twist()

        if self.front > 0.5:
            cmd.linear.x = 0.6
        elif self.front < 0.5:
            if (self.right > self.left):
                cmd.angular.z = -0.5 # turn right  
            else:
                cmd.angular.z = 0.5 # turn left 

        self.cmd_pub.publish(cmd)


        self.get_logger().debug(f"front={self.front}; left={self.left}; back={self.back}; right={self.right};") 
        self.get_logger().debug(f"cmd {cmd}") 



def main():
    rclpy.init()
    node = ExplorerNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()