import argparse
import time
import roslibpy


def receive_command(message):
    linear = message["linear"]["x"]
    angular = message["angular"]["z"]

    print(f"Linear velocity: {linear} m/s")
    print(f"Angular velocity: {angular} rad/s")


def main():
    parser = argparse.ArgumentParser(
        description="Test ROS 2 communication through ROS Bridge"
    )

    parser.add_argument("--host", required=True,
                        help="ROS Bridge server IP address")

    parser.add_argument("--port", type=int, default=9090,
                        help="ROS Bridge WebSocket port")

    args = parser.parse_args()

    client = roslibpy.Ros(
        host=args.host,
        port=args.port
    )

    topic = None

    try:
        client.run(timeout=10)

        if not client.is_connected:
            print("Connection failed.")
            return

        print("Connected to ROS Bridge:", client.is_connected)

        topic = roslibpy.Topic(
            client,
            "/cmd_vel",
            "geometry_msgs/msg/Twist"
        )

        topic.subscribe(receive_command)

        print("Listening for velocity commands...")
        print("Press Ctrl+C to stop.")

        while client.is_connected:
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nStopping subscriber.")

    except Exception as error:
        print(f"Communication error: {error}")

    finally:
        if topic is not None and client.is_connected:
            topic.unsubscribe()

        client.terminate()
        print("Connection closed.")


if __name__ == "__main__":
    main()
