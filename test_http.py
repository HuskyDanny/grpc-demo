#!/usr/bin/env python3
import subprocess
import sys
import time


def test_http_gateway():
    print("=== HTTP Gateway Demo Test ===")

    # Start gRPC server
    print("Starting gRPC server...")
    server_process = subprocess.Popen([sys.executable, "src/server.py"])
    time.sleep(2)

    # Start HTTP gateway
    print("Starting HTTP gateway...")
    gateway_process = subprocess.Popen([sys.executable, "src/http_gateway.py"])
    time.sleep(2)

    try:
        print("\n=== Testing with curl commands ===\n")

        # Test health check
        print("1. Health Check:")
        print("curl http://localhost:8080/health")
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8080/health"],
            capture_output=True,
            text=True,
        )
        print(f"Response: {result.stdout}\n")

        # Test create user
        print("2. Create User:")
        curl_cmd = [
            "curl",
            "-s",
            "-X",
            "POST",
            "-H",
            "Content-Type: application/json",
            "-d",
            '{"name": "Alice Johnson", "email": "alice@example.com"}',
            "http://localhost:8080/users",
        ]
        print(" ".join(curl_cmd))
        result = subprocess.run(curl_cmd, capture_output=True, text=True)
        print(f"Response: {result.stdout}\n")

        # Test get user
        print("3. Get User by ID:")
        print("curl http://localhost:8080/users/1")
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8080/users/1"],
            capture_output=True,
            text=True,
        )
        print(f"Response: {result.stdout}\n")

        # Test create another user
        print("4. Create Another User:")
        curl_cmd = [
            "curl",
            "-s",
            "-X",
            "POST",
            "-H",
            "Content-Type: application/json",
            "-d",
            '{"name": "Bob Wilson", "email": "bob@example.com"}',
            "http://localhost:8080/users",
        ]
        print(" ".join(curl_cmd))
        result = subprocess.run(curl_cmd, capture_output=True, text=True)
        print(f"Response: {result.stdout}\n")

        # Test list users
        print("5. List Users:")
        print("curl http://localhost:8080/users")
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8080/users"],
            capture_output=True,
            text=True,
        )
        print(f"Response: {result.stdout}\n")

        # Test list users with pagination
        print("6. List Users with Pagination:")
        print("curl 'http://localhost:8080/users?page=1&page_size=1'")
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8080/users?page=1&page_size=1"],
            capture_output=True,
            text=True,
        )
        print(f"Response: {result.stdout}\n")

        # Test non-existent user
        print("7. Get Non-existent User:")
        print("curl http://localhost:8080/users/999")
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8080/users/999"],
            capture_output=True,
            text=True,
        )
        print(f"Response: {result.stdout}\n")

        print("✅ HTTP Gateway test completed!")

    except Exception as e:
        print(f"❌ Error during test: {e}")

    finally:
        print("Stopping services...")
        gateway_process.terminate()
        server_process.terminate()

        try:
            gateway_process.wait(timeout=5)
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            gateway_process.kill()
            server_process.kill()

        print("Services stopped.")


if __name__ == "__main__":
    test_http_gateway()
