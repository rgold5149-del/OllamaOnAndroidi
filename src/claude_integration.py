#!/usr/bin/env python3
"""
Claude API Integration for Personal AI Robot Workstation
Integrates Anthropic's Claude for sensor analysis and command generation
"""

import os
from anthropic import Anthropic

class ClaudeRobotIntegration:
    """
    Handles Claude API integration for robot sensor analysis and decision-making
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize Claude client
        
        Args:
            api_key: Anthropic API key (uses CLAUDE_API_KEY env var if not provided)
        """
        self.api_key = api_key or os.getenv('CLAUDE_API_KEY')
        if not self.api_key:
            raise ValueError(
                "Claude API key not found. Set CLAUDE_API_KEY environment variable "
                "or pass api_key parameter."
            )
        
        self.client = Anthropic(api_key=self.api_key)
        self.conversation_history = []
        self.model = "claude-3-5-sonnet-20241022"
    
    def analyze_sensor_data(self, sensor_data: dict) -> str:
        """
        Analyze sensor data from robot (lidar, depth camera, etc.)
        
        Args:
            sensor_data: Dictionary containing sensor readings
                - lidar_distances: List of distance readings
                - depth_frame: Depth camera frame description
                - obstacles: Detected obstacles
        
        Returns:
            Claude's analysis and recommendations
        """
        message_content = f"""
You are an AI assistant for a mobile robot equipped with LiDAR and depth camera.
Analyze the following sensor data and provide recommendations:

Sensor Data:
{self._format_sensor_data(sensor_data)}

Provide:
1. Current environment assessment
2. Identified obstacles and their positions
3. Safe navigation paths
4. Recommended actions (move forward, turn, stop, etc.)
"""
        
        return self._send_message(message_content)
    
    def generate_navigation_command(self, current_state: dict, goal: str) -> str:
        """
        Generate navigation commands based on current state and goal
        
        Args:
            current_state: Current robot position and sensor state
            goal: Navigation goal/destination
        
        Returns:
            Recommended navigation command
        """
        message_content = f"""
Robot Navigation Command Generator

Current State:
{self._format_state(current_state)}

Goal: {goal}

Generate a safe navigation command considering:
1. Current obstacles
2. Robot capabilities (Kobuki base mobility)
3. Sensor limitations
4. Safety constraints

Provide specific velocity commands (linear/angular).
"""
        
        return self._send_message(message_content)
    
    def process_natural_language_command(self, command: str) -> str:
        """
        Convert natural language commands to robot actions
        
        Args:
            command: Natural language instruction (e.g., "go to the corner")
        
        Returns:
            Structured robot commands
        """
        message_content = f"""
Convert this natural language command for a mobile robot:
"{command}"

Break down into:
1. Intent
2. Required robot actions
3. Expected outcomes
4. Safety considerations
"""
        
        return self._send_message(message_content)
    
    def analyze_camera_frame(self, frame_description: str) -> str:
        """
        Analyze depth camera or RGB frames
        
        Args:
            frame_description: Description of camera frame content
        
        Returns:
            Analysis of observed scene
        """
        message_content = f"""
Analyze this camera frame from the robot's Orbbec Astra depth camera:

Frame Description:
{frame_description}

Provide:
1. Objects detected
2. Their approximate distances
3. Potential hazards
4. Recommendations for robot action
"""
        
        return self._send_message(message_content)
    
    def _send_message(self, content: str) -> str:
        """
        Send message to Claude and maintain conversation history
        
        Args:
            content: Message content
        
        Returns:
            Claude's response
        """
        self.conversation_history.append({
            "role": "user",
            "content": content
        })
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system="You are an AI assistant for a mobile robot. Provide concise, actionable responses.",
            messages=self.conversation_history
        )
        
        assistant_message = response.content[0].text
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })
        
        return assistant_message
    
    def _format_sensor_data(self, data: dict) -> str:
        """Format sensor data for Claude"""
        formatted = ""
        if 'lidar_distances' in data:
            formatted += f"LiDAR readings: {data['lidar_distances']}\n"
        if 'depth_frame' in data:
            formatted += f"Depth camera: {data['depth_frame']}\n"
        if 'obstacles' in data:
            formatted += f"Obstacles detected: {data['obstacles']}\n"
        return formatted
    
    def _format_state(self, state: dict) -> str:
        """Format robot state for Claude"""
        formatted = ""
        if 'position' in state:
            formatted += f"Position: {state['position']}\n"
        if 'orientation' in state:
            formatted += f"Orientation: {state['orientation']}\n"
        if 'battery' in state:
            formatted += f"Battery: {state['battery']}%\n"
        if 'velocity' in state:
            formatted += f"Current velocity: {state['velocity']}\n"
        return formatted
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []


if __name__ == "__main__":
    # Example usage
    try:
        claude = ClaudeRobotIntegration()
        
        # Example: Analyze sensor data
        sample_data = {
            "lidar_distances": [0.5, 0.6, 0.7, 1.2, 2.0],
            "depth_frame": "Wall at 1.5m, open space ahead",
            "obstacles": ["wall on right side"]
        }
        
        print("=== Sensor Analysis ===")
        analysis = claude.analyze_sensor_data(sample_data)
        print(analysis)
        
        # Example: Generate navigation command
        print("\n=== Navigation Command ===")
        state = {
            "position": (0, 0),
            "orientation": 0,
            "battery": 85,
            "velocity": (0, 0)
        }
        command = claude.generate_navigation_command(state, "reach the kitchen")
        print(command)
        
    except ValueError as e:
        print(f"Error: {e}")
        print("Please set CLAUDE_API_KEY environment variable")
