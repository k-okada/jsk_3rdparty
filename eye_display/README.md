# Eye Display Module

[![PlatformIO Build Workflow](https://github.com/sktometometo/eye-display/actions/workflows/main.yml/badge.svg)](https://github.com/sktometometo/eye-display/actions/workflows/main.yml)
[![Cakin Build and PlatformIO Build Workflow](https://github.com/sktometometo/eye-display/actions/workflows/full.yml/badge.svg)](https://github.com/sktometometo/eye-display/actions/workflows/full.yml)

https://github.com/user-attachments/assets/e2b44bc5-4f85-489f-b862-e851fd4cdf32

Eye Display Module

## Supported devices

1. Round Display Module with M5Stamp C3 (pio env name: `stampc3`) : https://www.switch-science.com/products/8098
2. Round Display Module with M5Stamp S3 (pio env name: `stamps3`) : https://www.switch-science.com/products/8971

## How to use

### Installation

First you have to install ROS and PlatformIO

```bash
pip install platformio
```

And then, you can build and upload the firmware to the device.

It is recommended to put this repo in a catkin workspace.

```bash
mkdir ~/catkin_ws/src
cd ~/catkin_ws
catkin init
cd ~/catkin_ws/src
git clone https://github.com/jsk-ros-pkg/jsk_3rdparty.git
cd eye_display
rosdep install --from-paths . --ignore-src -y -r
catkin build eye_display
source ~/catkin_ws/devel/setup.bash
```
If you do not want to download all jsk_3rdparty files, pleasea check `How to clone only this package` section.

### ROS 2 (Jazzy, USB serial)

With `eye_display` and `jsk_ros1_ros2_compat` in your workspace, build the
[micro_ros_agent](https://github.com/micro-ROS/micro-ROS-Agent/tree/jazzy)
from source. Run from the workspace root:

```bash
source /opt/ros/jazzy/setup.bash
git clone -b jazzy https://github.com/micro-ROS/micro-ROS-Agent.git src/micro-ROS-Agent
rosdep install --from-paths src/micro-ROS-Agent --ignore-src --rosdistro jazzy -y
colcon build --packages-up-to eye_display micro_ros_agent
source install/setup.bash
```

The existing `.launch` files and `*-ros` firmware remain available for ROS 1.

micro-ROS requires PlatformIO's Python environment at `~/.platformio/penv`.
Create it even if PlatformIO is already installed elsewhere:

```bash
sudo apt install python3-venv
python3 -m venv --system-site-packages ~/.platformio/penv
~/.platformio/penv/bin/python -m pip install --ignore-installed 'platformio==6.2.0'
```

From this package's source directory, upload the ROS 2 firmware and images.
Replace `stampc3` with `stamps3` for Stamp S3, and `/dev/ttyUSB0` with the port
shown by `~/.platformio/penv/bin/pio device list` (often `/dev/ttyACM0` for S3).
For permission errors on Ubuntu, run `sudo usermod -aG dialout "$USER"`,
then log out and log back in.

```bash
~/.platformio/penv/bin/pio run -e stampc3-ros2 -t uploadfs --upload-port /dev/ttyUSB0
~/.platformio/penv/bin/pio run -e stampc3-ros2 -t upload --upload-port /dev/ttyUSB0
ros2 launch eye_display demo.launch.py port:=/dev/ttyUSB0
ros2 run eye_display pub_eye_status.py
ros2 run eye_display demo_move_eye.py
```

The launch starts the serial Agent and sends `eye_asset_file` (default:
`launch/default.yaml`), `mode_right`, and `direction` to the device. Settings are
resent after a device or Agent restart. `start_agent:=false` uses an existing Agent.
ROS 2 topics retain `/eye_display/look_at` (`geometry_msgs/msg/Point`) and
`/eye_display/eye_status` (`std_msgs/msg/String`).

For two eyes, upload `*-ros2-right` and `*-ros2-left` firmware respectively, then run
`ros2 launch eye_display demo_dual.launch.py port_right:=/dev/ttyUSB0 port_left:=/dev/ttyUSB1`.
Use `ros2 run eye_display pub_eye_status.py --dual` to control both.
The firmware uses ROS domain 0; for another domain, add
`-DEYE_ROS_DOMAIN_ID=<id>` to its build flags and set the host's `ROS_DOMAIN_ID` to match.
ROS 2 currently uses serial; the existing I2C launch remains ROS 1 only.

### Simple demo (ROS 1)


https://github.com/user-attachments/assets/e2b44bc5-4f85-489f-b862-e851fd4cdf32


You can check basic functionalities with a demo firmware.

```bash
roscd eye_display
pio run -e stampc3-ros
pio run -e stampc3-ros -t uploadfs --upload-port <port to device>
pio run -e stampc3-ros -t upload --upload-port <port to device>
```

Please replace `stampc3` with `stamps3` if you use type 2 device.

After building and uploading the firmware, you can control the device through ROS topic

```bash
roslaunch eye_display demo.launch port:=<port to device> mode_right:=<true or false>
```

Then you can control the device with the demo scripts.

```bash
rosrun eye_display pub_eye_status.py
```

```bash
rosrun eye_display demo_move_eye.py
```


You can also directly control pupil position by publish a message to "/eye_display/look_at" topic.

```bash
rostopic pub -1 /eye_display/look_at geometry_msgs/Point "{x: 40.0, y: -10.0, z: 0.0}"

```

You can control emotion expression with eye by publishing a message to "/eye_display/eye_status" topic.

```bash
rostopic pub -1 /eye_display/eye_status std_msgs/String "data: 'happy'"
```

To get the list of  emotional expression of the eyes, you can use following command.

```bash
$rosparam get eye_display/eye_asset/names
[normal, blink, surprised, sleepy, angry, sad, happy]
```

#### I2C version

If you want to control the device through I2C bus, please use following env.

- `stampc3-i2c-right`: Stamp C3 device on right eye
- `stampc3-i2c-left`: Stamp C3 device on left eye
- `stamps3-i2c-right`: Stamp S3 device on right eye
- `stamps3-i2c-left`: Stamp S3 device on left eye

```bash
roscd eye_display
pio run -e stampc3-i2c-right
pio run -e stampc3-i2c-right -t uploadfs --upload-port <port to device>
pio run -e stampc3-i2c-right -t upload --upload-port <port to device>
```

Then you can control the device with I2C.

```bash
roslaunch eye_display demo.launch use_i2c:=true i2c_device:=<device number> i2c_bus:=<bus number>
```

See `node_scripts/ros_to_i2c.py` for control protocol.

To monitor the serial output in the dual I2C mode. Use the following logger tool.

```bash
./node_scripts/dual_serial_logger.py /dev/ttyACM0 /dev/ttyACM1 115200
```
#### Dual eye mode

You can start two device with `demo_dual.launch`

```bash
roslaunch eye_display demo_dual.launch use_i2c:=false port_right:=/dev/ttyACM0 port_left:=/dev/ttyACM1 baud:=115200 debug:=true
```

You can control dual eye status with demo scripts
```bash
rosrun eye_display pub_eye_status.py --dual --rate 0.3 --names sleepy surprised happy
```

### Description of direction

![eye_display_direction](./doc/eye_display_direction.svg)

### How to update image

![eye_layer_structure](./doc/eye_structure.svg)

## For Developers

### How to update msg

Message headers in [`lib/ros_lib`](./lib/ros_lib/) directory are automatically generated with `make_libraries.py` script in `rosserial_arduino` package.

And this repo provide easy way to update `ros_lib` as [update_ros_lib.sh](./scripts/update_ros_lib.sh).

So if you want to update message definition in [`msg`](./msg/) directory, please run the following command.

```bash
catkin build eye_display
source <path/to/catkin_ws>/devel/setup.bash
rosrun eye_display update_ros_lib.sh
```

### How to clone only this package

This feature requires git 2.27+, so if you use Ubuntu<=20.04, please install latest version of git https://git-scm.com/downloads/linux

```
$ git clone --filter=blob:none --sparse https://github.com/jsk-ros-pkg/jsk_3rdparty.git -b eye_display
$ git sparse-checkout set eye_display
```
