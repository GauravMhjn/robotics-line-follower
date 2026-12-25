# ROS 2 Line Follower

A Python ROS 2 project that simulates a line-following robot using five virtual reflectance sensors and a PD controller. The simulator integrates planar velocity commands and publishes sensor readings, odometry and RViz markers.

## Architecture

```text
simulator -- /line_sensors --> controller
    ^                              |
    +---------- /cmd_vel ----------+
    |
    +-- /odom
    +-- /visualization --> RViz
```

| Node | Publishes | Subscribes |
| --- | --- | --- |
| line_simulator | /line_sensors, /odom, /visualization | /cmd_vel |
| line_controller | /cmd_vel | /line_sensors |

The sensor array contains five values from left to right. A weighted average estimates the line position. Positive error turns the robot left. The controller reduces speed on larger errors and stops when the line is lost or sensor messages time out.

## ROS 2 Humble quick start

For Ubuntu 22.04 and ROS 2 Humble, follow the [complete first-time setup guide](HUMBLE_SETUP.md).

## Requirements

Ubuntu 22.04 with ROS 2 Humble, Python 3, colcon and RViz 2 is the intended environment. Use a native Ubuntu installation or an Ubuntu environment with graphical support for RViz. ROS 2 must be installed and sourced first.

## Build and run

From the repository root in a Bash terminal

```bash
source /opt/ros/humble/setup.bash
sudo apt update
sudo apt install python3-colcon-common-extensions python3-rosdep ros-humble-rviz2
# Initialize rosdep once if it has not already been initialized
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
ros2 launch line_follower demo.launch.py
```

If rosdep is already initialized, skip `sudo rosdep init`. In a second terminal

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch line_follower view.launch.py
```

RViz shows the dark track and blue robot arrow. The view is fixed at the origin. The robot eventually moves beyond the initial view; pan along the track using the RViz camera controls.

## Explore ROS 2

Run these commands in a sourced terminal while the demo is running.

```bash
ros2 node list
ros2 topic list
ros2 topic echo /line_sensors
ros2 topic echo /cmd_vel
ros2 topic hz /odom
ros2 param list /line_controller
ros2 param set /line_controller speed 0.25
```

Tune `kp`, `kd`, `speed` and `max_turn` in `src/line_follower/config/controller.yaml` or at runtime with `ros2 param set`. Larger proportional gain turns more aggressively. Derivative gain responds to changes in estimated error. Excessive gain can cause oscillation.

## Tests

```bash
colcon test --packages-select line_follower
colcon test-result --verbose
```

The pure Python tests cover sensor centering, error direction, lost-line detection and motion integration. For direct execution after installing pytest, run `PYTHONPATH=src/line_follower python3 -m pytest src/line_follower/test`.

## Project structure

```text
src/line_follower/
  package.xml
  setup.py
  setup.cfg
  resource/
  line_follower/
    model.py        # Track, sensors and motion
    simulator.py    # Simulation ROS node
    controller.py   # PD control ROS node
  launch/           # Demo and RViz launch files
  config/           # Controller parameters and RViz view
  test/             # Unit tests
```

## Interview discussion

- **Why separate nodes?** The controller can be reused with a physical sensor and motor driver by preserving the topic interfaces.
- **What is a topic?** An asynchronous ROS 2 communication channel with typed messages and publishers and subscribers.
- **How does PD control work?** The proportional term responds to current line offset. The derivative term responds to its rate of change.
- **What is odometry?** An estimate of motion and pose. Here it is computed from commanded velocities.
- **What happens if the line disappears?** The controller sends zero velocity. A sensor timeout also stops the robot.
- **What would you improve?** Add calibrated hardware sensor messages, wheel encoders, differential-drive kinematics, TF transforms, noise and integration tests.

## Scope

This is a kinematic simulation with ideal sensors, a sinusoidal track and no wheel slip or physical motor dynamics. It does not include a hardware driver or autonomous line reacquisition. The odometry uses the map frame directly and no TF tree is broadcast.

## GitHub

Initialize or use the existing Git repository, review the files and commit them. Create an empty repository on GitHub, then add its URL as the remote and push your branch. Update the maintainer details in package.xml before publishing. Build outputs are excluded by .gitignore.

## License

MIT. See LICENSE.
