#!/usr/bin/env python

import argparse
import itertools
import sys

from jsk_ros1_ros2_compat import rospy_rclpy_compat as ros_compat
from std_msgs.msg import String

NAMES = ["normal",
         "blink",
         "surprised",
         "sleepy",
         "angry",
         "sad",
         "happy"
         # "troubled",
         # "delighted",
         # "expecting",
         # "heart",
         # "shine",
         # "flustrated",
         # "boring",
    ]



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-d", "--dual", action="store_true", help="Enable dual mode")
    parser.add_argument("-n", "--names", nargs="+", help="List of eye status names")
    parser.add_argument("-r", "--rate", type=float, default=1.0/3, help="Set the rate")

    if ros_compat.ROS_VERSION == 2:
        from rclpy.utilities import remove_ros_args
        args = parser.parse_args(remove_ros_args(sys.argv)[1:])
    else:
        args = parser.parse_args(ros_compat.rospy.myargv()[1:])

    node = ros_compat.init_node("pub_eye_status")

    if args.rate <= 0:
        parser.error('--rate must be positive')
    topics = ["/right/eye_display/eye_status", "/left/eye_display/eye_status"] if args.dual else ["/eye_display/eye_status"]
    pubs = [ros_compat.create_publisher(node, topic, String, queue_size=10, latch=True)
            for topic in topics]
    names = args.names
    if names is None:
        parameter = topics[0].rsplit('/', 1)[0] + '/eye_asset/names'
        if ros_compat.ROS_VERSION == 2:
            parameter = '~names'
        names = ros_compat.get_param(node, parameter, NAMES)
    if not names:
        parser.error('At least one eye status name is required')
    ros_compat.loginfo(node, "eye status names {}".format(names))
    sequence = itertools.cycle(names)

    def publish(_event):
        name = next(sequence)
        ros_compat.loginfo(node, "Publishing eye_status: {}".format(name))
        for pub in pubs:
            pub.publish(String(data=name))

    timer = ros_compat.create_timer(node, 1.0 / args.rate, publish)
    publish(None)
    ros_compat.spin(node)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
