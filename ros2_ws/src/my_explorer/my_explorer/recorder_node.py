import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import os

class RecorderNode(Node):
    def __init__(self):
        super().__init__('recorder_node')

        self.target_image_topic = '/camera/image_raw'
        self.save_dir = './saved_images'
        os.makedirs(self.save_dir, exist_ok=True)

        self.bridge = CvBridge()
        self.counter = 0

        # Subscribe to the image topic
        self.image_sub = self.create_subscription(Image,self.target_image_topic,self.image_callback,10 )



    def image_callback(self, msg):
        try:
            # Convert ROS Image message to OpenCV BGR format
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # Formulate file path using sequence number or timestamp
            filename = os.path.join(self.save_dir, f'image_{self.counter:04d}.png')
            
            # Save the image using OpenCV
            cv2.imwrite(filename, cv_image)
            self.get_logger().info(f'Successfully saved: {filename}')
            
            self.counter += 1

        except Exception as e:
            self.get_logger().error(f"unable to convert image:{str(e)}")




def main():
    rclpy.init()
    node = RecorderNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()