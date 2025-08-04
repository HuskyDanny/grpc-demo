import logging
import os
import sys

import grpc

sys.path.append(os.path.join(os.path.dirname(__file__), "generated"))

import api_pb2
import api_pb2_grpc


def run_client():
    with grpc.insecure_channel("localhost:50051") as channel:
        stub = api_pb2_grpc.ApiServiceStub(channel)

        print("=== gRPC Client Demo ===\n")

        # Health Check
        print("1. Health Check")
        try:
            health_response = stub.HealthCheck(api_pb2.HealthCheckRequest())
            print(f"   Status: {health_response.status}")
            print(f"   Message: {health_response.message}\n")
        except grpc.RpcError as e:
            print(f"   Error: {e}\n")

        # Create User
        print("2. Creating a user")
        try:
            create_response = stub.CreateUser(
                api_pb2.CreateUserRequest(name="John Doe", email="john@example.com")
            )
            print(f"   Created user ID: {create_response.user.id}")
            print(f"   Name: {create_response.user.name}")
            print(f"   Email: {create_response.user.email}")
            print(f"   Message: {create_response.message}")
            user_id = create_response.user.id
            print()
        except grpc.RpcError as e:
            print(f"   Error: {e}\n")
            return

        # Create another user
        print("3. Creating another user")
        try:
            create_response2 = stub.CreateUser(
                api_pb2.CreateUserRequest(name="Jane Smith", email="jane@example.com")
            )
            print(f"   Created user ID: {create_response2.user.id}")
            print(f"   Name: {create_response2.user.name}")
            print(f"   Email: {create_response2.user.email}")
            print(f"   Message: {create_response2.message}\n")
        except grpc.RpcError as e:
            print(f"   Error: {e}\n")

        # Get User
        print("4. Getting user by ID")
        try:
            get_response = stub.GetUser(api_pb2.GetUserRequest(user_id=user_id))
            print(f"   Found user ID: {get_response.user.id}")
            print(f"   Name: {get_response.user.name}")
            print(f"   Email: {get_response.user.email}")
            print(f"   Message: {get_response.message}\n")
        except grpc.RpcError as e:
            print(f"   Error: {e.details()}\n")

        # Get non-existent user
        print("5. Getting non-existent user")
        try:
            get_response = stub.GetUser(api_pb2.GetUserRequest(user_id=999))
            print(f"   Message: {get_response.message}\n")
        except grpc.RpcError as e:
            print(f"   Error: {e.details()}\n")

        # List Users
        print("6. Listing all users")
        try:
            list_response = stub.ListUsers(
                api_pb2.ListUsersRequest(page=1, page_size=10)
            )
            print(f"   Total users: {list_response.total_count}")
            for user in list_response.users:
                print(f"   - ID: {user.id}, Name: {user.name}, Email: {user.email}")
            print()
        except grpc.RpcError as e:
            print(f"   Error: {e}\n")

        print("=== Client Demo Complete ===")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_client()
