#!/usr/bin/env python3
import subprocess
import sys
import time


def test_grpc_demo():
    print("=== gRPC Demo Test ===")

    # Start server
    print("Starting gRPC server...")
    server_process = subprocess.Popen([sys.executable, "src/server.py"])

    # Give server time to start
    time.sleep(2)

    try:
        # Run client
        print("Running client...")
        client_result = subprocess.run(
            [sys.executable, "src/client.py"],
            capture_output=True,
            text=True,
            timeout=10,
        )

        print("Client output:")
        print(client_result.stdout)

        if client_result.stderr:
            print("Client errors:")
            print(client_result.stderr)

        if client_result.returncode == 0:
            print("✅ Test completed successfully!")
        else:
            print(f"❌ Client failed with return code: {client_result.returncode}")

    except subprocess.TimeoutExpired:
        print("❌ Client timed out")
    except Exception as e:
        print(f"❌ Error running client: {e}")

    finally:
        # Clean up server
        print("Stopping server...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()
        print("Server stopped.")


if __name__ == "__main__":
    test_grpc_demo()
