import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu
from cv_bridge import CvBridge
import cv2
import os
import csv

class EurocRecorder(Node):
    def __init__(self):
        super().__init__('euroc_recorder')

        self.declare_parameter('output_dir',  '~/dataset')
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('imu_topic',   '/imu')

        output_dir  = os.path.expanduser(
            self.get_parameter('output_dir').get_parameter_value().string_value)
        image_topic = self.get_parameter('image_topic').get_parameter_value().string_value
        imu_topic   = self.get_parameter('imu_topic').get_parameter_value().string_value

        self.output_dir   = output_dir
        self.cam0_dir     = os.path.join(output_dir, 'mav0', 'cam0', 'data')
        self.imu0_dir     = os.path.join(output_dir, 'mav0', 'imu0')
        self.cam_csv_path = os.path.join(output_dir, 'mav0', 'cam0', 'data.csv')
        self.ts_file_path = os.path.join(output_dir, 'mav0', 'cam0', 'TimeStamp.txt')

        os.makedirs(self.cam0_dir, exist_ok=True)
        os.makedirs(self.imu0_dir, exist_ok=True)

        self.cam_csv = open(self.cam_csv_path, 'w', newline='')
        self.imu_csv = open(os.path.join(self.imu0_dir, 'data.csv'), 'w', newline='')
        self.ts_file = open(self.ts_file_path, 'w')

        self.cam_writer = csv.writer(self.cam_csv)
        self.imu_writer = csv.writer(self.imu_csv)

        self.cam_writer.writerow(['#timestamp [ns]', 'filename'])
        self.imu_writer.writerow([
            '#timestamp [ns]',
            'w_RS_S_x [rad s^-1]', 'w_RS_S_y [rad s^-1]', 'w_RS_S_z [rad s^-1]',
            'a_RS_S_x [m s^-2]',   'a_RS_S_y [m s^-2]',   'a_RS_S_z [m s^-2]'
        ])

        self.bridge      = CvBridge()
        self.image_count = 0
        self.imu_count   = 0

        # Offset to make sim time look like real nanosecond timestamps
        # Adds 1600000000 seconds (year ~2020) to sim time
        self.time_offset_ns = 1600000000 * 1000000000

        self.create_subscription(Image, image_topic, self.image_callback, 10)
        self.create_subscription(Imu,   imu_topic,   self.imu_callback,   100)

        self.get_logger().info('EuRoC Recorder started')
        self.get_logger().info(f'  Output : {output_dir}/mav0/')
        self.get_logger().info(f'  Camera : {image_topic}')
        self.get_logger().info(f'  IMU    : {imu_topic}')
        self.get_logger().info('Drive the robot then Ctrl+C to stop')

    def get_ts(self, stamp):
        # Use ROS header stamp + offset to get 19-digit nanosecond timestamp
        ts = int(stamp.sec) * 1000000000 + int(stamp.nanosec)
        ts += self.time_offset_ns
        return ts

    def image_callback(self, msg):
        ts_ns    = self.get_ts(msg.header.stamp)
        filename = f'{ts_ns}.png'
        filepath = os.path.join(self.cam0_dir, filename)

        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        cv2.imwrite(filepath, cv_image)

        self.cam_writer.writerow([ts_ns, filename])
        self.cam_csv.flush()

        self.ts_file.write(f'{ts_ns}\n')
        self.ts_file.flush()

        self.image_count += 1
        if self.image_count % 30 == 0:
            self.get_logger().info(
                f'Images: {self.image_count}  IMU: {self.imu_count}')

    def imu_callback(self, msg):
        ts_ns = self.get_ts(msg.header.stamp)

        self.imu_writer.writerow([
            ts_ns,
            f'{msg.angular_velocity.x:.9f}',
            f'{msg.angular_velocity.y:.9f}',
            f'{msg.angular_velocity.z:.9f}',
            f'{msg.linear_acceleration.x:.9f}',
            f'{msg.linear_acceleration.y:.9f}',
            f'{msg.linear_acceleration.z:.9f}'
        ])
        self.imu_csv.flush()
        self.imu_count += 1

    def shutdown(self):
        self.cam_csv.close()
        self.imu_csv.close()
        self.ts_file.close()

        self.get_logger().info('─' * 40)
        self.get_logger().info('Recording complete')
        self.get_logger().info(f'  Images : {self.image_count}')
        self.get_logger().info(f'  IMU    : {self.imu_count}')
        self.get_logger().info(f'  Ratio  : {self.imu_count/max(self.image_count,1):.1f} IMU/frame')
        self.get_logger().info(f'  TS file: {self.ts_file_path}')

        # Validate
        if self.imu_count < self.image_count * 3:
            self.get_logger().warn('IMU count low — check /imu topic is publishing')
        else:
            self.get_logger().info('✅ IMU/image ratio looks good')

        # Show sample timestamps
        with open(self.ts_file_path) as f:
            lines = f.readlines()
        if lines:
            self.get_logger().info(f'  First TS : {lines[0].strip()}')
            self.get_logger().info(f'  Last TS  : {lines[-1].strip()}')
            self.get_logger().info(f'  TS length: {len(lines[0].strip())} digits (need 19)')
        self.get_logger().info('─' * 40)


def main():
    rclpy.init()
    node = EurocRecorder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()