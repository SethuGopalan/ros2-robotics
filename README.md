
# ROS 2 Robotics — Connecting Genesis Simulation with NVIDIA Jetson

A practical engineering foundation for distributed robotics, Edge AI, and Physical AI using ROS 2 Jazzy, NVIDIA Jetson Orin Nano Super, Genesis, and Python.

---

## 1. Introduction

Modern robotics development requires more than mechanical design and motor control. It involves physics simulation, distributed communication, sensor integration, intelligent decision-making, and reliable software architecture.

This project demonstrates how a simulated robotic platform running on a Windows development laptop can receive movement commands from an NVIDIA Jetson device running ROS 2.

The objective is to establish a reusable robotics development environment where engineers can experiment with robotic concepts before investing in physical hardware.

This repository is the third component of a broader Physical AI development initiative:

1. NVIDIA Jetson hardware and software configuration.
2. Genesis physics simulation and robotic modeling.
3. ROS 2 distributed communication and robotic control.

---

## 2. Project Objectives

- Establish communication between Windows and NVIDIA Jetson.
- Configure ROS 2 Jazzy for distributed robotics development.
- Integrate Genesis with ROS 2 through ROS Bridge.
- Implement remote velocity-based motor control.
- Support forward, backward, and rotational movement.
- Implement remote robot reset functionality.
- Implement automatic stopping when commands expire.
- Handle communication interruptions.
- Establish a foundation for future AI-driven robotics applications.

---

## 3. System Architecture

The architecture separates physics simulation from the external robotic command system.

```mermaid
flowchart TD
    subgraph Jetson["NVIDIA Jetson Orin Nano Super"]
        A[ROS 2 Jazzy]
        B[Velocity Publisher]
        C[Reset Publisher]
        D[ROS Bridge Server]

        A --> B
        A --> C
        B -->|/cmd_vel| D
        C -->|/reset_robot| D
    end

    D <-->|WebSocket TCP 9090| E

    subgraph Windows["Windows Development Laptop"]
        E[ROSLIBPY Client]
        F[Thread-Safe Command Handler]
        G[Robot Controller]
        H[Genesis Physics Engine]
        I[Four-Wheel Mobile Robot]

        E --> F
        F --> G
        G --> H
        H --> I
    end
```

### 3.1 NVIDIA Jetson Responsibilities

- Host the ROS 2 environment.
- Run the ROS Bridge WebSocket server.
- Publish robotic movement commands.
- Publish robot reset requests.
- Provide a foundation for future edge-based intelligence.

### 3.2 Windows Development Laptop Responsibilities

- Run the Genesis physics simulation.
- Load and visualize the URDF robot.
- Receive ROS 2 messages through ROS Bridge.
- Convert movement commands into wheel velocities.
- Execute physics simulation.
- Handle command expiration and communication interruptions.

### 3.3 Communication Architecture

| Component | Technology |
|---|---|
| Robotics middleware | ROS 2 Jazzy |
| Communication bridge | ROS Bridge |
| Network protocol | WebSocket |
| Default TCP port | 9090 |
| Python communication library | roslibpy |
| Physics simulation | Genesis |
| GPU computation | PyTorch and CUDA |
| Robot description | URDF |

The Windows application communicates with ROS 2 through ROS Bridge. A native ROS 2 installation on Windows is not required for this implementation.

---

## 4. Hardware and Software Environment

### 4.1 Development Laptop

| Component | Configuration |
|---|---|
| Laptop | ASUS ROG Zephyrus M16 |
| Processor | Intel Core i9-12900H |
| GPU | NVIDIA GeForce RTX 3070 Ti Laptop GPU |
| GPU memory | 8 GB |
| Operating system | Windows 11 |
| Development environment | Visual Studio Code |
| Python | 3.12.10 for integrated simulation |

### 4.2 NVIDIA Jetson

| Component | Configuration |
|---|---|
| Device | NVIDIA Jetson Orin Nano Super |
| Architecture | ARM64 / aarch64 |
| Memory | 8 GB nominal |
| Storage | 512 GB NVMe SSD nominal |
| Operating system | Ubuntu 24.04.4 LTS |
| Jetson Linux | L4T R39.2.1 |
| Python | 3.12.3 |
| ROS distribution | Jazzy |

### 4.3 Python Libraries

| Library | Tested environment version |
|---|---|
| Genesis World | 1.5.0 |
| PyTorch | 2.11.0+cu128 |
| NumPy | 2.5.5 |
| roslibpy | 2.1.0 |

The integrated controller was tested using an existing Genesis Python virtual environment.

A fresh installation using only this repository has not yet been independently validated.

---

## 5. Repository Structure

```text
ros2-robotics/
│
├── README.md
├── requirements.txt
├── .gitignore
│
├── ros_connection_test.py
├── ros_robot_control.py
└── mobile_robot.urdf
```

### 5.1 ros_connection_test.py

A lightweight Python application that establishes a WebSocket connection with ROS Bridge and subscribes to the ROS 2 velocity topic.

Features:

- Configurable server IP address.
- Configurable WebSocket port.
- Connection timeout.
- ROS 2 message subscription.
- Linear and angular velocity reporting.
- Exception handling.
- Connection cleanup.

### 5.2 ros_robot_control.py

The integrated Genesis and ROS 2 robot controller.

Features:

- GPU-accelerated physics simulation.
- URDF robot loading.
- Four-wheel motor control.
- ROS 2 velocity command subscription.
- Thread-safe command processing.
- Remote robot reset.
- Automatic command expiration.
- Communication-loss handling.

### 5.3 mobile_robot.urdf

The Unified Robot Description Format model defining the four-wheel robotic platform.

The URDF is included in this repository to allow the simulation to run without requiring a separate Genesis repository checkout.

---

## 6. ROS 2 Jazzy Installation on NVIDIA Jetson

### 6.1 Operating System Verification

Connect to the Jetson through SSH.

```bash
ssh developer@192.168.1.100
```

The username and IP address used throughout this document are examples. Replace them with the configuration of your own device.

Verify the operating system:

```bash
cat /etc/os-release
```

Verify the hardware architecture:

```bash
uname -m
```

ROS 2 Jazzy targets Ubuntu 24.04, including supported ARM64 environments.

### 6.2 Configure Locale

```bash
sudo apt update
sudo apt install locales
```

```bash
sudo locale-gen en_US en_US.UTF-8
```

```bash
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
```

```bash
export LANG=en_US.UTF-8
```

### 6.3 Configure ROS 2 Package Sources

Enable the Ubuntu Universe repository:

```bash
sudo apt install software-properties-common
sudo add-apt-repository universe
```

Install curl:

```bash
sudo apt update
sudo apt install curl
```

Retrieve the latest ROS APT source package:

```bash
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
```

Download the package:

```bash
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo ${UBUNTU_CODENAME:-${VERSION_CODENAME}})_all.deb"
```

Install the package:

```bash
sudo dpkg -i /tmp/ros2-apt-source.deb
```

Refresh the package index:

```bash
sudo apt update
```

The ROS package source configuration may change over time. Refer to the official ROS 2 Jazzy installation documentation if the package source installation fails.

### 6.4 Install ROS 2 Jazzy

Install the ROS Base distribution:

```bash
sudo apt install ros-jazzy-ros-base
```

The ROS Base installation provides the middleware and command-line tools without requiring the complete desktop visualization environment.

### 6.5 Configure the ROS Environment

```bash
source /opt/ros/jazzy/setup.bash
```

To configure ROS automatically for future Bash sessions:

```bash
echo "source /opt/ros/jazzy/setup.bash" >> ~/.bashrc
```

```bash
source ~/.bashrc
```

### 6.6 Verify ROS Installation

```bash
echo $ROS_DISTRO
```

Expected output:

```text
jazzy
```

List available ROS topics:

```bash
ros2 topic list
```

Observed output:

```text
/parameter_events
/rosout
```

This confirms that the ROS 2 command-line environment is available.

### 6.7 Installation Considerations

The tested Jetson environment uses NVIDIA Jetson Linux and Ubuntu 24.04.

Avoid performing an operating system release upgrade without first verifying compatibility with NVIDIA Jetson Linux, JetPack, and ROS 2.

The installation commands above provide a reference setup procedure. A complete clean-device installation was not repeated during the final integration tests.

---

## 7. ROS Bridge Installation and Configuration

### 7.1 What Is ROS Bridge?

ROS Bridge provides an interface between ROS and external applications that communicate using supported network protocols.

In this project, ROS Bridge exposes a WebSocket interface that allows the Windows Python application to subscribe to ROS 2 topics without running a native ROS 2 installation.

### 7.2 Install ROS Bridge

On NVIDIA Jetson:

```bash
sudo apt update
sudo apt install ros-jazzy-rosbridge-server
```

The tested ROS Bridge package version was 2.7.1.

### 7.3 Start the WebSocket Server

```bash
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
```

Observed output:

```text
Rosbridge WebSocket server started on port 9090
```

Keep this terminal running while executing the Windows applications.

### 7.4 Verify Network Connectivity

From Windows PowerShell:

```powershell
Test-NetConnection 192.168.1.100 -Port 9090
```

Expected output:

```text
RemotePort       : 9090
TcpTestSucceeded : True
```

This confirms TCP connectivity to the ROS Bridge server.

A successful TCP connection does not independently verify ROS message transmission. The Python subscriber test provides application-level validation.

### 7.5 Network Security

The ROS Bridge server used in this project is intended for a trusted development network.

- Do not expose port 9090 directly to the public internet.
- Restrict access using appropriate firewall rules.
- Avoid publishing personal network configuration.
- Use authenticated and encrypted communication for production deployments.
- Treat the default development configuration as unsuitable for untrusted networks.

---

## 8. Windows Python Development Environment

### 8.1 Clone the Repository

```cmd
git clone https://github.com/SethuGopalan/ros2-robotics.git
```

```cmd
cd ros2-robotics
```

The repository URL assumes publication under the project author's GitHub account.

### 8.2 Create a Python Virtual Environment

Python 3.12 is recommended for reproducing the integrated simulation environment.

```cmd
py -3.12 -m venv venv
```

Activate the environment from Windows Command Prompt:

```cmd
venv\Scripts\activate.bat
```

For PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 8.3 Upgrade pip

```cmd
python -m pip install --upgrade pip
```

### 8.4 Install GPU-Enabled PyTorch

```cmd
python -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
```

### 8.5 Install Genesis and ROS Communication Dependencies

```cmd
python -m pip install genesis-world==1.5.0 numpy==2.5.5 roslibpy==2.1.0
```

Alternatively, use the repository requirements file after it has been configured:

```cmd
python -m pip install -r requirements.txt
```

### 8.6 Verify Installed Packages

```cmd
python --version
```

```cmd
python -m pip show genesis-world torch numpy roslibpy
```

```cmd
python -m pip check
```

Verify PyTorch GPU availability:

```cmd
python -c "import torch; print(torch.cuda.is_available())"
```

Expected output on a compatible GPU-enabled installation:

```text
True
```

### 8.7 Reuse an Existing Genesis Environment

Developers who have already configured the companion Genesis Robotics project can reuse its Python virtual environment.

Example:

```cmd
E:\Genesis\venv\Scripts\activate.bat
```

Verify the current Python interpreter:

```cmd
python --version
```

The integrated controller was successfully executed using this approach.

The project directory and Python virtual environment do not need to be located in the same folder.

---

## 9. ROS 2 Communication Test

### 9.1 Start ROS Bridge on Jetson

```bash
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
```

### 9.2 Start the Windows Python Subscriber

```cmd
python ros_connection_test.py --host 192.168.1.100
```

To specify a different port:

```cmd
python ros_connection_test.py --host 192.168.1.100 --port 9090
```

Observed output:

```text
Connected to ROS Bridge: True
Listening for velocity commands...
Press Ctrl+C to stop.
```

### 9.3 Publish a Velocity Message

Open another SSH terminal connected to Jetson.

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.45}, angular: {z: 0.2}}"
```

### 9.4 Verify Message Reception

Observed Windows subscriber output:

```text
Linear velocity: 0.45 m/s
Angular velocity: 0.2 rad/s
```

### 9.5 Communication Test Results

| Parameter | Published | Received | Result |
|---|---|---|---|
| Linear velocity | 0.45 m/s | 0.45 m/s | Passed |
| Angular velocity | 0.2 rad/s | 0.2 rad/s | Passed |

The test confirms successful end-to-end message transmission from NVIDIA Jetson to the Windows Python application.

### 9.6 Stop the Subscriber

Press:

```text
Ctrl+C
```

Observed output:

```text
Stopping subscriber.
Connection closed.
```

---

## 10. ROS 2 Topics and Message Types

### 10.1 Velocity Topic

```text
/cmd_vel
```

Message type:

```text
geometry_msgs/msg/Twist
```

The Twist message contains linear and angular velocity vectors.

```text
linear:
    x
    y
    z

angular:
    x
    y
    z
```

The current robot controller uses:

| Field | Purpose | Unit |
|---|---|---|
| linear.x | Forward or backward movement | m/s |
| angular.z | Rotation around vertical axis | rad/s |

The remaining fields are not used by this implementation.

### 10.2 Reset Topic

```text
/reset_robot
```

Message type:

```text
std_msgs/msg/Empty
```

The Empty message acts as a reset trigger and does not require a data payload.

### 10.3 Inspect Available Topics

```bash
ros2 topic list
```

Inspect velocity topic information:

```bash
ros2 topic info /cmd_vel
```

Inspect reset topic information:

```bash
ros2 topic info /reset_robot
```

Monitor incoming velocity messages:

```bash
ros2 topic echo /cmd_vel
```

These commands are useful for debugging distributed robotics applications.

---

## 11. Four-Wheel Robot Configuration

The simulated robot uses a four-wheel mobile platform described using URDF.

### 11.1 Physical Parameters

| Parameter | Value |
|---|---|
| Wheel radius | 0.15 m |
| Wheel separation | 0.70 m |
| Wheelbase | 0.70 m |
| Chassis mass | 10 kg |
| Individual wheel mass | 1 kg |
| Total nominal mass | 14 kg |
| Motorized joints | 4 |

### 11.2 Wheel Joint Configuration

```python
joint_names = [
    "front_left_joint",
    "front_right_joint",
    "rear_left_joint",
    "rear_right_joint"
]
```

The robot uses continuous rotational wheel joints.

### 11.3 Degrees of Freedom

The motor controller retrieves the wheel degrees of freedom using the current Genesis joint API.

```python
motor_dofs = [
    idx
    for name in joint_names
    for idx in robot.get_joint(name).dofs_idx_local
]
```

The companion Genesis simulation identified the motor indices as:

```text
[6, 7, 8, 9]
```

These indices are retrieved dynamically rather than hardcoded.

### 11.4 Robot Modeling

The URDF defines:

- Chassis geometry.
- Wheel geometry.
- Collision geometry.
- Mass properties.
- Inertia tensors.
- Joint positions.
- Joint rotation axes.

The robot is an idealized simulation model rather than a mechanically complete production robot.

For detailed URDF design and physics simulation documentation, refer to the companion Genesis Robotics repository.

---

## 12. Robot Kinematics and Motor Control

### 12.1 Velocity Conversion

ROS 2 publishes linear and angular velocity commands.

The Genesis motor controller requires individual wheel angular velocities.

The controller converts these commands using ideal differential-drive kinematics.

### 12.2 Left Wheel Angular Velocity

$$
\omega_L = \frac{v-\omega L/2}{r}
$$

### 12.3 Right Wheel Angular Velocity

$$
\omega_R = \frac{v+\omega L/2}{r}
$$

Where:

| Symbol | Description |
|---|---|
| v | Robot linear velocity |
| ω | Robot angular velocity |
| L | Distance between left and right wheels |
| r | Wheel radius |
| ωL | Left wheel angular velocity |
| ωR | Right wheel angular velocity |

### 12.4 Python Implementation

```python
def calculate_wheel_speeds(linear, angular):

    left_speed = (
        linear - angular * wheel_separation / 2
    ) / wheel_radius

    right_speed = (
        linear + angular * wheel_separation / 2
    ) / wheel_radius

    return left_speed, right_speed
```

### 12.5 Four-Wheel Velocity Assignment

```python
wheel_speeds = np.array([
    left_speed,
    right_speed,
    left_speed,
    right_speed
], dtype=float)
```

The front and rear wheels on each side receive the same velocity command.

### 12.6 Example Calculation

For a forward command of 0.2 m/s:

```text
Linear velocity  = 0.2 m/s
Angular velocity = 0.0 rad/s
Wheel radius     = 0.15 m
```

Both sides receive approximately:

```text
1.333 rad/s
```

For a rotational command of 0.5 rad/s with zero linear velocity:

```text
Left wheels  = -1.167 rad/s
Right wheels =  1.167 rad/s
```

These values represent commanded wheel speeds, not independently measured physical velocities.

### 12.7 Motor Controller Configuration

```python
robot.set_dofs_kp(
    np.zeros(4),
    dofs_idx_local=motor_dofs
)
```

```python
robot.set_dofs_kv(
    np.full(4, 20.0),
    dofs_idx_local=motor_dofs
)
```

The controller uses velocity-based motor commands.

```python
robot.control_dofs_velocity(
    wheel_speeds,
    dofs_idx_local=motor_dofs
)
```

### 12.8 Kinematic Limitations

The robot uses four-wheel skid-steer movement.

Ideal differential-drive equations provide a useful initial control approximation. Actual turning behavior can be affected by:

- Wheel slip.
- Surface friction.
- Wheel geometry.
- Mass distribution.
- Contact dynamics.
- Motor response.

Precise kinematic calibration remains future work.

---

## 13. Thread-Safe Command Processing

### 13.1 Asynchronous Communication

ROS Bridge messages arrive asynchronously through the Python communication client.

The physics simulation runs in its own main execution loop.

Shared command variables must therefore be accessed safely.

### 13.2 Thread Synchronization

```python
from threading import Lock

command_lock = Lock()
```

The ROS callback updates the latest command while holding the lock.

```python
with command_lock:
    linear_velocity = message["linear"]["x"]
    angular_velocity = message["angular"]["z"]
    last_command_time = time.monotonic()
```

The simulation loop reads the command state using the same lock.

### 13.3 Command Processing Architecture

```mermaid
flowchart TD
    A[ROS Velocity Message] --> B[ROSLIBPY Callback]
    B --> C[Acquire Thread Lock]
    C --> D[Update Command State]
    D --> E[Release Thread Lock]

    F[Genesis Simulation Loop] --> G[Read Shared Command State]
    E --> G
    G --> H[Check Reset and Timeout]
    H --> I[Calculate Wheel Speeds]
    I --> J[Apply Motor Commands]
    J --> K[Advance Physics Simulation]
    K --> F
```

The architecture separates asynchronous network communication from physics execution.

---

## 14. Integrated Robot Control

### 14.1 Start the Controller

Ensure ROS Bridge is running on Jetson.

From Windows:

```cmd
python ros_robot_control.py --host 192.168.1.100
```

The Genesis viewer opens and displays the four-wheel mobile robot.

The controller subscribes to:

```text
/cmd_vel
/reset_robot
```

### 14.2 Forward Movement

On Jetson:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.0}}"
```

Observed behavior:

- Robot moves forward.
- The command expires.
- The robot stops automatically.

Result: Passed.

### 14.3 Backward Movement

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: -0.2}, angular: {z: 0.0}}"
```

Observed behavior:

- Robot moves backward.
- The robot stops after command expiration.

Result: Passed.

### 14.4 Left Rotation

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.5}}"
```

Observed behavior:

- Robot rotates left.

Result: Passed.

### 14.5 Right Rotation

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: -0.5}}"
```

Observed behavior:

- Robot rotates right.

Result: Passed.

### 14.6 Stop Command

A zero velocity message requests zero wheel velocity.

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

### 14.7 Continuous Movement

```bash
ros2 topic pub --rate 2 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}, angular: {z: 0.0}}"
```

This publishes movement commands at 2 Hz.

Press Ctrl+C to terminate the publisher.

Continuous publishing should be used carefully because the robot may continue moving as long as commands are received.

---

## 15. Remote Robot Reset

### 15.1 Publish Reset Request

```bash
ros2 topic pub --once /reset_robot std_msgs/msg/Empty "{}"
```

### 15.2 Reset Processing

The reset callback sets a shared reset flag.

```python
def receive_reset(message):

    global reset_requested

    with command_lock:
        reset_requested = True
```

The simulation loop checks the reset flag and clears the stored movement command.

The scene is then reset:

```python
scene.reset()
```

Zero wheel velocities are applied after resetting.

### 15.3 Reset Validation

The integrated reset test successfully returned the simulated robot to its original state.

### 15.4 Reset Considerations

Resetting the robot does not terminate external ROS publishers.

If a continuous velocity publisher remains active, new movement commands can cause the robot to move again immediately after resetting.

Stop continuous publishers before performing a stationary reset test.

---

## 16. Command Timeout and Communication-Loss Handling

### 16.1 Command Timeout

The controller uses a two-second command expiration interval.

```python
command_timeout = 2.0
```

The time of the latest command is recorded using:

```python
time.monotonic()
```

A monotonic clock avoids problems caused by changes to the system wall clock.

### 16.2 Automatic Stopping

The simulation loop evaluates the age of the most recent command.

```python
if not client.is_connected or elapsed > command_timeout:

    linear = 0.0
    angular = 0.0
```

When the command expires, the controller requests zero wheel velocities.

The timeout is a wall-clock duration, not a measured simulation-time stopping distance.

### 16.3 Communication-Loss Test

Start continuous movement:

```bash
ros2 topic pub --rate 2 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.1}, angular: {z: 0.0}}"
```

While the robot is moving:

1. Stop ROS Bridge using Ctrl+C.
2. Observe the simulated robot.
3. Stop the continuous publisher.
4. Confirm that the robot stops.

### 16.4 Observed Results

The robot stopped after communication with ROS Bridge was interrupted.

This confirms functional stopping behavior in the tested simulation environment.

### 16.5 Safety Limitations

The current timeout and communication-loss handling are software-level simulation features.

They are not substitutes for:

- Hardware emergency-stop systems.
- Motor-controller watchdogs.
- Safety-rated control systems.
- Collision avoidance.
- Physical robot risk assessment.

Automatic reconnection behavior and stale-command handling after rapid reconnection require additional testing before physical deployment.

---

## 17. Simulation Camera Configuration

The controller uses a fixed camera position for visualizing the robot.

```python
scene = gs.Scene(
    show_viewer=True,
    viewer_options=gs.options.ViewerOptions(
        camera_pos=(2.0, 2.0, 3.0),
        camera_lookat=(0.0, 0.0, 0.15),
        camera_fov=40
    )
)
```

The camera configuration provides an elevated perspective of the robotic platform.

The camera does not automatically follow the robot.

Future improvements may include:

- Dynamic camera tracking.
- First-person robot cameras.
- Multiple sensor viewpoints.
- RGB and depth image generation.
- Computer vision integration.

---

## 18. Functional Testing and Validation

The integrated system was tested using an NVIDIA Jetson connected to a Windows development laptop through a local Ethernet network.

### 18.1 Test Results

| Test | Result |
|---|---|
| Jetson SSH connectivity | Passed |
| ROS 2 Jazzy environment | Passed |
| ROS Bridge startup | Passed |
| Windows-to-Jetson TCP connectivity | Passed |
| Python WebSocket connection | Passed |
| ROS 2 message transmission | Passed |
| Python message reception | Passed |
| Genesis controller initialization | Passed |
| Forward movement | Passed |
| Backward movement | Passed |
| Left rotation | Passed |
| Right rotation | Passed |
| Automatic command expiration | Passed |
| Remote robot reset | Passed |
| Continuous command publishing | Passed |
| Communication-loss stopping | Passed |
| Clean subscriber shutdown | Passed |
| Clean integrated controller shutdown | Pending final confirmation |
| Automatic reconnection | Not validated |
| Quantitative motion accuracy | Not validated |
| Physical hardware deployment | Not implemented |

### 18.2 Validation Methodology

The tests were performed through:

- ROS 2 command-line publishers.
- Python subscriber output.
- Visual observation of the Genesis simulation.
- Manual communication interruption.
- Manual robot reset.

### 18.3 Validation Scope

The results demonstrate functional integration between ROS 2 and Genesis.

They do not constitute:

- Automated regression testing.
- Formal safety certification.
- Quantitative robotics benchmarking.
- Autonomous navigation validation.
- Physical robot deployment validation.

---

## 19. Troubleshooting

### 19.1 ROS Commands Not Recognized

Possible cause:

The ROS environment has not been sourced.

Solution:

```bash
source /opt/ros/jazzy/setup.bash
```

Verify:

```bash
echo $ROS_DISTRO
```

### 19.2 ROS Bridge Connection Failure

Verify that the server is running:

```bash
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
```

Check Windows connectivity:

```powershell
Test-NetConnection 192.168.1.100 -Port 9090
```

Verify:

- Jetson IP address.
- Network connectivity.
- WebSocket port.
- Firewall configuration.
- ROS Bridge server status.

### 19.3 Python Module Not Found

Verify the active Python environment:

```cmd
python --version
```

```cmd
where python
```

Install the required communication library:

```cmd
python -m pip install roslibpy==2.1.0
```

For the integrated simulation, ensure Genesis, NumPy, and compatible PyTorch packages are installed.

### 19.4 Incorrect Server IP Address

The controller requires the ROS Bridge host address.

```cmd
python ros_robot_control.py --host 192.168.1.100
```

Replace the example address with the actual Jetson IP address.

### 19.5 Python Syntax Error After Updating Code

During development, a syntax error occurred because new code was inserted into the existing file rather than replacing it completely.

Ensure that obsolete code is removed when replacing a complete script.

### 19.6 Deprecated Genesis DOF API

Earlier implementations used:

```python
robot.get_joint(name).dof_idx_local
```

The updated implementation uses:

```python
robot.get_joint(name).dofs_idx_local
```

The returned indices are flattened into the motor DOF list.

### 19.7 Robot Continues Moving After Reset

A persistent ROS velocity publisher can continue sending commands after the robot has been reset.

Inspect the velocity topic:

```bash
ros2 topic info /cmd_vel
```

Inspect running ROS publishers:

```bash
ps -ef | grep "ros2 topic pub"
```

Stop the relevant publisher using Ctrl+C in its original terminal.

If necessary, identify its process ID and terminate that specific process.

### 19.8 Reset Message Received but Robot Does Not Reset

The original controller set a reset flag but did not process it inside the simulation loop.

The updated controller:

1. Checks the reset flag.
2. Clears the stored velocity commands.
3. Resets the simulation scene.
4. Applies zero wheel velocities.

The corrected implementation was functionally validated.

### 19.9 Robot Moves Outside the Camera View

The current camera position is fixed.

Use the Genesis viewer controls to adjust the camera or publish a robot reset command.

Automatic camera tracking remains future work.

### 19.10 GPU Temperature Monitoring

Monitor NVIDIA GPU utilization and temperature:

```cmd
nvidia-smi -l 2
```

Avoid running multiple GPU-intensive simulations unnecessarily.

Stop the simulation if temperatures become excessive or the system becomes unstable.

### 19.11 Jetson Operating System Updates

NVIDIA Jetson uses a specialized Linux software stack.

Review compatibility before upgrading the operating system, NVIDIA drivers, JetPack, or CUDA components.

---

## 20. Current Limitations

This project establishes the communication and simulation foundation for Physical AI.

The current implementation does not include:

- Autonomous decision-making.
- Reinforcement learning policies.
- Computer vision models.
- Sensor fusion.
- LiDAR integration.
- Simultaneous localization and mapping.
- Autonomous path planning.
- Physical motor controllers.
- Hardware emergency-stop systems.
- Production-grade network authentication.
- Automated performance benchmarking.

The robot responds to externally published velocity commands rather than independently deciding how to move.

---

## 21. Future AI and Robotics Development

The architecture provides a foundation for integrating more advanced robotic intelligence.

### 21.1 Computer Vision

Potential technologies:

- OpenCV.
- YOLO-based object detection.
- PyTorch computer vision models.
- Semantic segmentation.
- Depth estimation.

### 21.2 Transfer Learning

Pretrained perception models can be adapted to specialized robotic environments using domain-specific datasets.

### 21.3 Reinforcement Learning

Potential applications:

- Navigation.
- Obstacle avoidance.
- Motion optimization.
- Adaptive robotic control.

Algorithms such as PPO and SAC may be explored in future simulation experiments.

### 21.4 Imitation Learning

Human demonstrations and teleoperation trajectories may be collected to train robotic policies.

Potential approaches include behavioral cloning and demonstration-based policy learning.

### 21.5 Sensor Fusion

Future systems may combine information from:

- RGB cameras.
- Depth cameras.
- LiDAR.
- IMU sensors.
- Wheel encoders.

Sensor fusion can improve localization, perception, and environmental awareness.

### 21.6 Domain Randomization

Simulation parameters may be varied during training:

- Lighting.
- Surface friction.
- Robot mass.
- Object placement.
- Sensor noise.
- Environmental conditions.

Domain randomization may improve the robustness of policies transferred to physical environments.

### 21.7 Distributed AI Training

Potential technologies:

- Ray.
- Ray RLlib.
- Ray Tune.
- MLflow.
- PyTorch distributed training.

These technologies may support scalable experimentation, model training, hyperparameter optimization, and experiment tracking.

### 21.8 Edge AI Deployment

Future trained models may be optimized and deployed on NVIDIA Jetson using compatible inference frameworks.

Potential technologies include:

- ONNX.
- TensorRT.
- PyTorch.
- ROS 2 inference nodes.

GPU-based model inference on Jetson is not part of the current validated implementation.

### 21.9 Simulation-to-Reality

The long-term development process may include:

```mermaid
flowchart TD
    A[Robotics Concept] --> B[URDF Modeling]
    B --> C[Physics Simulation]
    C --> D[ROS 2 Integration]
    D --> E[Sensor Integration]
    E --> F[AI Model Training]
    F --> G[Policy Validation]
    G --> H[Edge Deployment]
    H --> I[Physical Robot Testing]
    I --> J[Continuous Improvement]
```

Simulation-to-reality transfer requires additional engineering, calibration, validation, and physical safety measures.

---

## 22. Related Physical AI Projects

### 22.1 NVIDIA Jetson Setup

Hardware configuration, operating system installation, remote development, NVIDIA software environment, and troubleshooting.

https://github.com/SethuGopalan/nvidia-jetson-setup

### 22.2 Genesis Robotics

GPU-accelerated physics simulation, URDF modeling, four-wheel motor control, keyboard teleoperation, and robotic visualization.

https://github.com/SethuGopalan/genesis-robotics

### 22.3 ROS 2 Robotics

Distributed robotic communication, ROS Bridge integration, remote motor control, command expiration, and simulation reset.

This repository connects the previous two projects into a distributed robotics development environment.

---

## 23. Official Documentation and References

- ROS 2 Jazzy Documentation  
  https://docs.ros.org/en/jazzy/

- ROS 2 Jazzy Ubuntu Installation  
  https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html

- ROS Bridge Suite  
  https://github.com/RobotWebTools/rosbridge_suite

- ROSLIBPY Documentation  
  https://roslibpy.readthedocs.io/

- Genesis Documentation  
  https://genesis-world.readthedocs.io/

- NVIDIA Jetson Developer Resources  
  https://developer.nvidia.com/embedded-computing

- PyTorch  
  https://pytorch.org/

- URDF Documentation  
  https://docs.ros.org/en/jazzy/Tutorials/Intermediate/URDF/URDF-Main.html

---

## 24. Conclusion

This project demonstrates how robotics simulation and distributed robotic communication can be integrated using accessible development hardware and open robotics technologies.

By combining NVIDIA Jetson, ROS 2 Jazzy, ROS Bridge, Python, and Genesis, the project establishes a functional foundation for remotely controlling a simulated robotic platform.

The validated implementation includes:

- Distributed ROS 2 communication.
- GPU-accelerated physics simulation.
- Four-wheel robotic control.
- Forward and backward movement.
- Left and right rotation.
- Remote simulation reset.
- Automatic command expiration.
- Communication-loss stopping.

Rather than immediately investing in physical robotic hardware, engineers can use this architecture to explore, visualize, and validate robotic concepts within a simulation environment.

The next stage is to extend this foundation with perception, intelligent control, machine learning, sensor integration, and eventually physical robotic deployment.

---

## Author

**Sethu Gopalan**

Software Engineering | Machine Learning | MLOps | Edge AI | Physical AI

GitHub: https://github.com/SethuGopalan

> From an idea to simulation, from simulation to intelligence, and from intelligence to physical reality.
