import logging
import os
import sys
import time
from concurrent import futures
from typing import Dict

import grpc

sys.path.append(os.path.join(os.path.dirname(__file__), "generated"))

import api_pb2
import api_pb2_grpc


class ApiServiceImpl(api_pb2_grpc.ApiServiceServicer):
    def __init__(self):
        self.users: Dict[int, api_pb2.User] = {}
        self.next_user_id = 1

    def GetUser(self, request, context):
        user_id = request.user_id
        if user_id in self.users:
            return api_pb2.UserResponse(
                user=self.users[user_id], message="User found successfully"
            )
        else:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"User with ID {user_id} not found")
            return api_pb2.UserResponse(message="User not found")

    def CreateUser(self, request, context):
        user = api_pb2.User(
            id=self.next_user_id,
            name=request.name,
            email=request.email,
            created_at=int(time.time()),
        )
        self.users[self.next_user_id] = user
        self.next_user_id += 1

        return api_pb2.UserResponse(user=user, message="User created successfully")

    def ListUsers(self, request, context):
        page = max(1, request.page or 1)
        page_size = min(100, max(1, request.page_size or 10))

        all_users = list(self.users.values())
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        users_page = all_users[start_idx:end_idx]

        return api_pb2.ListUsersResponse(users=users_page, total_count=len(all_users))

    def HealthCheck(self, request, context):
        return api_pb2.HealthCheckResponse(
            status="healthy", message="Server is running"
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    api_pb2_grpc.add_ApiServiceServicer_to_server(ApiServiceImpl(), server)

    listen_addr = "[::]:50051"
    server.add_insecure_port(listen_addr)

    print(f"Starting gRPC server on {listen_addr}")
    server.start()

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        print("Server stopping...")
        server.stop(0)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    serve()
