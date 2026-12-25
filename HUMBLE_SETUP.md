# First-time setup with ROS 2 Humble

This guide assumes Ubuntu 22.04 LTS (Jammy), a desktop session for RViz, and an internet connection. ROS 2 Humble binary packages target Ubuntu 22.04. If using Windows, install Ubuntu 22.04 in WSL 2 or a virtual machine first. Use a graphical desktop or WSL with GUI support for RViz.

## 1. Check Ubuntu

Open Terminal with Ctrl+Alt+T.

```bash
lsb_release -a
```

Look for Ubuntu 22.04 and jammy. If you have a different release, use a matching ROS distribution or install Ubuntu 22.04 before continuing.

## 2. Install ROS 2 Humble

Set the locale and enable the Universe repository.

```bash
sudo apt update
sudo apt install locales software-properties-common curl
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
sudo add-apt-repository universe
```

Install the ROS apt source package using the current release from the ROS infrastructure project.

```bash
ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F '"tag_name"' | awk -F'"' '{print $4}')
echo "$ROS_APT_SOURCE_VERSION"
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.jammy_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
sudo apt update
sudo apt install ros-humble-desktop
```

If the download fails or the version is empty, consult the official installation guide linked below before continuing.

## 3. Source ROS

Run this in each new terminal before using ROS commands.

```bash
source /opt/ros/humble/setup.bash
echo $ROS_DISTRO
ros2 --help
```

The distribution should print `humble`. To source it automatically in Bash terminals, optionally add it once to your shell configuration.

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
```

## 4. Install development tools

```bash
sudo apt install git python3-colcon-common-extensions python3-rosdep python3-pytest
sudo rosdep init
rosdep update
```

If rosdep says the default sources list already exists, continue with `rosdep update`.

## 5. Get the project

If you already have the project folder, open a terminal in its root, the folder containing README.md and src. Otherwise clone your GitHub repository, replacing the example URL with its actual URL.

```bash
mkdir -p ~/ros2_ws
cd ~/ros2_ws
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git line_follower_project
cd line_follower_project
ls
```

You should see README.md and src. This repository root serves as the colcon workspace.

## 6. Install dependencies and build

From the repository root

```bash
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y --rosdistro humble
colcon build --symlink-install
source install/setup.bash
ros2 pkg list | grep line_follower
```

The last command should print `line_follower`. Source the workspace after building in every terminal that uses this project.

## 7. Run the simulation

Terminal 1, from the repository root

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch line_follower demo.launch.py
```

Leave it running. The simulator publishes five sensor readings and the controller sends velocity commands.

Terminal 2, from the same repository root

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch line_follower view.launch.py
```

RViz displays a blue arrow and the track. If the robot leaves the view, pan along the track. Use Ctrl+C in each terminal to stop.

## 8. Learn from the running nodes

In a third terminal, source both environments as above and run

```bash
ros2 node list
ros2 topic list
ros2 topic echo /line_sensors
```

Press Ctrl+C to stop the stream. Try these individually

```bash
ros2 topic echo /cmd_vel
ros2 topic hz /odom
ros2 param get /line_controller kp
ros2 param set /line_controller speed 0.25
```

The controller subscribes to sensor values and publishes Twist commands. The simulator consumes those commands and updates the pose.

## 9. Run tests

From the repository root with both environments sourced

```bash
colcon test --packages-select line_follower
colcon test-result --verbose
```

## Troubleshooting

- `ros2: command not found` means ROS is missing or the Humble setup script has not been sourced.
- `Package 'line_follower' not found` means the workspace was not built or sourced. Check the build output and run `source install/setup.bash` from the repository root.
- If RViz cannot open a display, check your desktop or WSL GUI support. The simulation can run without RViz.
- If the arrow stops, inspect `/line_sensors` and `/cmd_vel`. The controller stops on lost line or missing sensor data.
- If you edit Python or configuration files, rebuild if needed and source the workspace again.

## Official references

- [ROS 2 Humble Ubuntu installation](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)
- [ROS 2 Humble tutorials](https://docs.ros.org/en/humble/Tutorials.html)
