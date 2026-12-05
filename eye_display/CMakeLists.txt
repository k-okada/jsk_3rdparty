if("$ENV{ROS_VERSION}" EQUAL 2)
  cmake_minimum_required(VERSION 3.8)
else()
  cmake_minimum_required(VERSION 2.8.3)
endif()
project(eye_display)

if("$ENV{ROS_VERSION}" EQUAL 2)
  find_package(ament_cmake_auto REQUIRED)
  ament_auto_find_build_dependencies(REQUIRED jsk_ros1_ros2_compat)

  jsk_ros1_ros2_compat_install_python(PROGRAMS
    node_scripts/demo_move_eye.py
    node_scripts/pub_eye_status.py
    node_scripts/publish_config.py
  )
  install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})
  # Keep firmware headers out of the host installation.
  ament_package()
else()
find_package(catkin REQUIRED COMPONENTS)

catkin_package()

include_directories()

catkin_install_python(PROGRAMS
  node_scripts/build.py node_scripts/demo_move_eye.py node_scripts/pub_eye_status.py
  node_scripts/ros_to_i2c.py
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/node_scripts)
endif()
