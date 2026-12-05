#!/usr/bin/env python

import itertools

from jsk_ros1_ros2_compat import rospy_rclpy_compat as ros_compat
from geometry_msgs.msg import Point


def main():
    node = ros_compat.init_node("demo_move_eye")
    scale = float(ros_compat.get_param(node, '~scale', 10.0))
    pub = ros_compat.create_publisher(node, "/eye_display/look_at", Point, queue_size=1)
    positions = itertools.cycle([
        ("center", 0.0, 0.0), ("right", 1.0, 0.0), ("bottom", 0.0, 1.0),
        ("left", -1.0, 0.0), ("top", 0.0, -1.0)])

    def publish(_event):
        name, x, y = next(positions)
        msg = Point(x=scale * x, y=scale * y, z=0.0)
        ros_compat.loginfo(node, "Move to {} {}".format(name, msg))
        pub.publish(msg)

    timer = ros_compat.create_timer(node, 1.0, publish)
    publish(None)
    ros_compat.spin(node)


if __name__ == "__main__":
    main()
