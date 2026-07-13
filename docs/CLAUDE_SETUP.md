# Claude AI Integration for Robot Workstation

This guide covers integrating Anthropic's Claude API with your robot for sensor analysis, decision-making, and natural language command processing.

---

## Setup

### 1. Get Claude API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign up or log in
3. Navigate to **API Keys** section
4. Create a new API key
5. **Copy and save securely** (you won't see it again)

Your key will look like: `sk-ant-v0-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` — Claude API client
- `python-dotenv` — Environment variable management
- ROS 2 message packages

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API key:

```
CLAUDE_API_KEY=sk-ant-v0-your-actual-key-here
```

**Important**: Never commit `.env` to GitHub. It's already in `.gitignore`.

---

## Usage

### Option 1: Standalone Python Script

Test Claude integration without ROS 2:

```bash
python src/claude_integration.py
```

This runs example sensor analysis and navigation commands.

### Option 2: ROS 2 Node (Integrated)

Start the Claude ROS 2 node alongside your robot system:

```bash
# In your ROS 2 workspace
source install/setup.bash

# Launch the node
ros2 run claude_robot_node claude_robot_node
```

The node will:
- Subscribe to `/scan` (LiDAR data)
- Subscribe to `/camera/depth/image_raw` (depth camera)
- Publish to `/claude/analysis` (AI analysis)
- Publish to `/cmd_vel` (robot commands)

---

## API Methods

### ClaudeRobotIntegration Class

#### `analyze_sensor_data(sensor_data: dict) -> str`
Analyzes LiDAR and depth camera data.

```python
sensor_data = {
    "lidar_distances": [0.5, 0.6, 0.7, 1.2, 2.0],
    "depth_frame": "Wall at 1.5m ahead",
    "obstacles": ["wall on right"]
}
analysis = claude.analyze_sensor_data(sensor_data)
print(analysis)
```

#### `generate_navigation_command(current_state: dict, goal: str) -> str`
Generates safe navigation commands.

```python
state = {
    "position": (0, 0),
    "orientation": 0,
    "battery": 85,
    "velocity": (0, 0)
}
command = claude.generate_navigation_command(state, "go to kitchen")
print(command)
```

#### `process_natural_language_command(command: str) -> str`
Converts natural language to robot actions.

```python
response = claude.process_natural_language_command("move forward slowly")
print(response)
```

#### `analyze_camera_frame(frame_description: str) -> str`
Analyzes depth or RGB camera frames.

```python
response = claude.analyze_camera_frame("Door detected ahead, 2 meters away")
print(response)
```

---

## Pricing & Costs

Claude API uses a **pay-as-you-go model**:
- Input: ~$3 per 1M tokens
- Output: ~$15 per 1M tokens

For typical robot sensor analysis (100-500 tokens per query), expect **~$0.01-0.05 per analysis call**.

To minimize costs:
- Batch sensor data (analyze every 2-5 seconds, not continuously)
- Use concise prompts
- Clear conversation history periodically

---

## Troubleshooting

### "Claude API key not found"
- Check `.env` file exists and has `CLAUDE_API_KEY`
- Verify key is correct (starts with `sk-ant-v0-`)
- Reload environment: `source ~/.bashrc` or restart terminal

### "Connection timeout"
- Check internet connection
- Verify API key is valid at console.anthropic.com
- Check Anthropic status page for service issues

### "Rate limited"
- Claude API has rate limits based on your plan
- Reduce query frequency or batch requests
- Contact Anthropic support for higher limits

---

## Security Best Practices

1. **Never commit API keys**
   - Use `.env` file (in `.gitignore`)
   - Use environment variables

2. **Rotate keys regularly**
   - Generate new keys periodically
   - Delete old/unused keys

3. **Restrict key permissions**
   - Use Claude API only (don't share with other services)
   - Monitor usage at console.anthropic.com

4. **On production robots**
   - Use environment variable injection
   - Consider using Kubernetes secrets or HashiCorp Vault
   - Never hardcode keys

---

## References

- [Anthropic Claude API Docs](https://docs.anthropic.com)
- [ROS 2 Documentation](https://docs.ros.org/en/jazzy/)
