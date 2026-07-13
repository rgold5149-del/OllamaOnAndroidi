#!/usr/bin/env python3
"""
ROS 2 Node: Claude AI Integration for Robot
Subscribes to sensor topics and publishes AI-generated commands
"""

import os
from dotenv import load_dotenv
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan, Image
from std_msgs.msg import String
from claude_integration import ClaudeRobotIntegration


class ClaudeRobotNode(Node):
    """ROS 2 Node for Claude AI integration"""
    
    def __init__(self):
        super().__init__('claude_robot_node')
        
        # Load environment variables
        load_dotenv()
        
        # Initialize Claude
        self.claude = ClaudeRobotIntegration()
        self.get_logger().info("Claude integration initialized")
        
        # Current sensor data
        self.latest_scan = None
        self.latest_image = None
        
        # Subscribers
        self.scan_subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )
        
        self.image_subscription = self.create_subscription(
            Image,
            '/camera/depth/image_raw',
            self.image_callback,
            10
        )
        
        # Publishers
        self.cmd_vel_publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.analysis_publisher = self.create_publisher(String, '/claude/analysis', 10)
        
        # Timer for periodic analysis
        self.timer = self.create_timer(2.0, self.analyze_and_command)
        
        self.get_logger().info("Claude ROS2 Node started")
    
    def scan_callback(self, msg: LaserScan):
        """Handle LiDAR scan data"""
        self.latest_scan = msg
    
    def image_callback(self, msg: Image):
        """Handle depth camera data"""
        self.latest_image = msg
    
    def analyze_and_command(self):
        """Periodically analyze sensors and generate commands"""
        if self.latest_scan is None:
            return
        
        try:
            # Prepare sensor data for Claude
            sensor_data = {
                "lidar_distances": list(self.latest_scan.ranges[:36]),  # Front 180°
                "depth_frame": "Depth camera data available",
                "obstacles": self.detect_obstacles()
            }
            
            # Get Claude's analysis
            analysis = self.claude.analyze_sensor_data(sensor_data)
            self.get_logger().info(f"Claude Analysis: {analysis[:100]}...")
            
            # Publish analysis
            msg = String()
            msg.data = analysis
            self.analysis_publisher.publish(msg)
            
            # Generate and publish navigation command
            self.generate_command()
            
        except Exception as e:
            self.get_logger().error(f"Error in analysis: {str(e)}")
    
    def detect_obstacles(self) -> list:
        """Detect obstacles from LiDAR scan"""
        if self.latest_scan is None:
            return []
        
        obstacles = []
        threshold = 0.5  # meters
        
        for i, distance in enumerate(self.latest_scan.ranges):
            if distance < threshold:
                angle = self.latest_scan.angle_min + (i * self.latest_scan.angle_increment)
                obstacles.append(f"Obstacle at {angle:.2f}rad, {distance:.2f}m away")
        
        return obstacles[:5]  # Return top 5 obstacles
    
    def generate_command(self):
        """Generate navigation command from Claude"""
        try:
            current_state = {
                "position": (0.0, 0.0),
                "orientation": 0.0,
                "battery": 85,
                "velocity": (0.0, 0.0)
            }
            
            command = self.claude.generate_navigation_command(
                current_state,
                "explore the room safely"
            )
            
            # Parse and publish command
            # This is a simplified example - in production, parse Claude's output
            twist = Twist()
            twist.linear.x = 0.1  # Move forward
            twist.angular.z = 0.0
            
            self.cmd_vel_publisher.publish(twist)
            
        except Exception as e:
            self.get_logger().error(f"Error generating command: {str(e)}")


def main(args=None):
    rclpy.init(args=args)
    node = ClaudeRobotNode()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
