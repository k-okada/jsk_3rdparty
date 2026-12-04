#!/usr/bin/env python3
"""Send the existing eye asset YAML to the micro-ROS firmware."""

import json
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import String, UInt32
import yaml


def configuration_hash(data):
    value = 2166136261
    for byte in data:
        value = ((value ^ byte) * 16777619) & 0xffffffff
    return value


class EyeConfiguration(Node):
    def __init__(self):
        super().__init__('eye_display_config')
        path = self.declare_parameter('eye_asset_file', '').value
        mode_right = self.declare_parameter('mode_right', True).value
        direction = self.declare_parameter('direction', 1).value
        with open(path) as stream:
            assets = yaml.safe_load(stream)
        names = assets.get('names') if isinstance(assets, dict) else None
        if not isinstance(names, list) or not names or len(set(names)) != len(names):
            raise ValueError('eye_asset/names must be a nonempty list of unique names')
        for name in names:
            if not isinstance(name, str) or not name or len(name.encode('utf-8')) >= 128:
                raise ValueError('Eye asset names must contain 1 to 127 UTF-8 bytes')
            if not isinstance(assets.get(name), dict):
                raise ValueError('Missing eye asset: {}'.format(name))
        payload = json.dumps(
            dict(mode_right=mode_right, direction=direction, eye_asset=assets),
            separators=(',', ':'), allow_nan=False)
        if len(payload.encode('utf-8')) >= 6144:
            raise ValueError('Eye configuration must be smaller than 6144 bytes')
        self.message = String(data=payload)
        self.expected_hash = configuration_hash(payload.encode('utf-8'))
        self.last_ack = None
        self.publisher = self.create_publisher(String, 'eye_display/config', 1)
        self.subscription = self.create_subscription(
            UInt32, 'eye_display/configuration_hash', self.acknowledge,
            qos_profile_sensor_data)
        # Retry after startup, device reset, or an Agent reconnect.
        self.timer = self.create_timer(1.0, self.send_configuration)

    def acknowledge(self, message):
        if message.data == self.expected_hash:
            if self.last_ack is None:
                self.get_logger().info('Eye configuration applied')
            self.last_ack = time.monotonic()
        else:
            self.last_ack = None

    def send_configuration(self):
        if self.last_ack is None or time.monotonic() - self.last_ack > 3.0:
            self.publisher.publish(self.message)


def main():
    rclpy.init()
    node = None
    try:
        node = EyeConfiguration()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
