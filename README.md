# ROS2_RandomWorldMapping

This is my ROS2 learning project. I am trying to make a robot drive around by itself in a simulated world and build a map of it.

I am still learning so some things might not be perfect 

---

## What I am trying to do

- Spawn a TurtleBot3 robot in Ignition Gazebo
- Make it avoid walls and drive around on its own
- Use the LiDAR sensor to build a map of the world
- Record sensor data along the way

---

## How to run it

```bash
cd ~/My_Project/ROS2_RandomWorldMapping/ros2_ws
colcon build --packages-select my_explorer
source install/setup.bash
ros2 launch my_explorer explorer_launch.py
```

---

## What is inside

- `explorer_node.py` — controls the robot, tries to avoid walls
- `recorder_node_2.py` — records sensor data
- `explorer_launch.py` — starts everything at once

---

## What I learned

- How ROS2 nodes, topics, publishers and subscribers work
- How to write a launch file
- How SLAM builds a map from LiDAR data
- How Ignition Gazebo connects to ROS2

---

Still a work in progress! 🚀
