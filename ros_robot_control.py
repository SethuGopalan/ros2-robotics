import argparse
import time
from pathlib import Path
from threading import Lock

import genesis as gs
import numpy as np
import roslibpy


# Command-line configuration
parser = argparse.ArgumentParser(
    description="Control a Genesis robot through ROS 2"
)

parser.add_argument("--host", required=True,
                    help="ROS Bridge server IP address")

parser.add_argument("--port", type=int, default=9090,
                    help="ROS Bridge WebSocket port")

args = parser.parse_args()


# Portable URDF file path
BASE_DIR = Path(__file__).resolve().parent
URDF_PATH = BASE_DIR / "mobile_robot.urdf"


# Robot physical parameters
wheel_radius = 0.15
wheel_separation = 0.70
command_timeout = 2.0


# Initialize Genesis
gs.init(backend=gs.gpu)


# Create the simulation environment
scene = gs.Scene(
    show_viewer=True,
    viewer_options=gs.options.ViewerOptions(
        camera_pos=(2.0, 2.0, 3.0),
        camera_lookat=(0.0, 0.0, 0.15),
        camera_fov=40
    )
)


# Add ground surface
scene.add_entity(gs.morphs.Plane())


# Load the robot
robot = scene.add_entity(
    gs.morphs.URDF(
        file=str(URDF_PATH),
        pos=(0, 0, 0.3),
        fixed=False
    )
)

scene.build()


# Define wheel joints
joint_names = [
    "front_left_joint",
    "front_right_joint",
    "rear_left_joint",
    "rear_right_joint"
]


# Retrieve motor DOF indices
motor_dofs = [
    idx
    for name in joint_names
    for idx in robot.get_joint(name).dofs_idx_local
]

print("Motor DOF indices:", motor_dofs)


# Configure motor gains
robot.set_dofs_kp(
    np.zeros(4),
    dofs_idx_local=motor_dofs
)

robot.set_dofs_kv(
    np.full(4, 20.0),
    dofs_idx_local=motor_dofs
)


# Shared command state
linear_velocity = 0.0
angular_velocity = 0.0
last_command_time = 0.0
reset_requested = False

command_lock = Lock()


# Convert robot velocity to wheel speeds
def calculate_wheel_speeds(linear, angular):

    left_speed = (
        linear - angular * wheel_separation / 2
    ) / wheel_radius

    right_speed = (
        linear + angular * wheel_separation / 2
    ) / wheel_radius

    return left_speed, right_speed


# Receive velocity commands
def receive_command(message):

    global linear_velocity
    global angular_velocity
    global last_command_time

    with command_lock:

        linear_velocity = message["linear"]["x"]
        angular_velocity = message["angular"]["z"]
        last_command_time = time.monotonic()

    print("Command received:", message)


# Receive reset commands
def receive_reset(message):

    global reset_requested

    with command_lock:
        reset_requested = True

    print("Robot reset requested.")


# Configure ROS Bridge connection
client = roslibpy.Ros(
    host=args.host,
    port=args.port
)

topic = None
reset_topic = None


try:

    client.run(timeout=10)

    if not client.is_connected:
        raise ConnectionError("Unable to connect to ROS Bridge.")

    print("Connected to ROS Bridge:", client.is_connected)

    # Velocity topic
    topic = roslibpy.Topic(
        client,
        "/cmd_vel",
        "geometry_msgs/msg/Twist"
    )

    topic.subscribe(receive_command)

    # Reset topic
    reset_topic = roslibpy.Topic(
        client,
        "/reset_robot",
        "std_msgs/msg/Empty"
    )

    reset_topic.subscribe(receive_reset)

    print("Robot controller is ready.")
    print("Press Ctrl+C to stop.")

    # Main simulation loop
    while True:

        with command_lock:

            should_reset = reset_requested

            if should_reset:
                reset_requested = False
                linear_velocity = 0.0
                angular_velocity = 0.0
                last_command_time = 0.0

            linear = linear_velocity
            angular = angular_velocity

            elapsed = (
                time.monotonic() - last_command_time
            )

        # Reset robot to its initial state
        if should_reset:

            scene.reset()

            robot.control_dofs_velocity(
                np.zeros(4),
                dofs_idx_local=motor_dofs
            )

            print("Robot reset completed.")

            scene.step()
            continue

        # Stop when disconnected or command expires
        if not client.is_connected or elapsed > command_timeout:

            linear = 0.0
            angular = 0.0

        # Calculate wheel velocities
        left_speed, right_speed = calculate_wheel_speeds(
            linear, angular
        )

        wheel_speeds = np.array([
            left_speed,
            right_speed,
            left_speed,
            right_speed
        ], dtype=float)

        # Apply motor commands
        robot.control_dofs_velocity(
            wheel_speeds,
            dofs_idx_local=motor_dofs
        )

        # Advance simulation
        scene.step()


except KeyboardInterrupt:

    print("\nStopping robot controller.")


except Exception as error:

    print(f"Controller error: {error}")


finally:

    if client.is_connected:

        if topic is not None:
            topic.unsubscribe()

        if reset_topic is not None:
            reset_topic.unsubscribe()

    client.terminate()

    print("Connection closed.")
    print("Simulation ended.")
