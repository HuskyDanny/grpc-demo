import json
import logging
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import grpc

sys.path.append(os.path.join(os.path.dirname(__file__), "generated"))

import api_pb2
import api_pb2_grpc


class HTTPToGRPCHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.grpc_channel = grpc.insecure_channel("localhost:50051")
        self.grpc_stub = api_pb2_grpc.ApiServiceStub(self.grpc_channel)
        super().__init__(*args, **kwargs)

    def _send_json_response(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _send_error(self, status_code, message):
        self._send_json_response(status_code, {"error": message})

    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query_params = parse_qs(parsed_path.query)

        try:
            if path == "/health":
                response = self.grpc_stub.HealthCheck(api_pb2.HealthCheckRequest())
                self._send_json_response(
                    200, {"status": response.status, "message": response.message}
                )

            elif path.startswith("/users/") and len(path.split("/")) == 3:
                user_id = int(path.split("/")[2])
                response = self.grpc_stub.GetUser(
                    api_pb2.GetUserRequest(user_id=user_id)
                )
                self._send_json_response(
                    200,
                    {
                        "user": {
                            "id": response.user.id,
                            "name": response.user.name,
                            "email": response.user.email,
                            "created_at": response.user.created_at,
                        },
                        "message": response.message,
                    },
                )

            elif path == "/users":
                page = int(query_params.get("page", [1])[0])
                page_size = int(query_params.get("page_size", [10])[0])

                response = self.grpc_stub.ListUsers(
                    api_pb2.ListUsersRequest(page=page, page_size=page_size)
                )

                users = []
                for user in response.users:
                    users.append(
                        {
                            "id": user.id,
                            "name": user.name,
                            "email": user.email,
                            "created_at": user.created_at,
                        }
                    )

                self._send_json_response(
                    200,
                    {
                        "users": users,
                        "total_count": response.total_count,
                        "page": page,
                        "page_size": page_size,
                    },
                )

            else:
                self._send_error(404, "Not found")

        except grpc.RpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                self._send_error(404, e.details())
            else:
                self._send_error(500, f"gRPC error: {e.details()}")
        except ValueError as e:
            self._send_error(400, f"Invalid request: {str(e)}")
        except Exception as e:
            self._send_error(500, f"Internal error: {str(e)}")

    def do_POST(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        try:
            if path == "/users":
                content_length = int(self.headers.get("Content-Length", 0))
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode())

                if "name" not in data or "email" not in data:
                    self._send_error(400, "Missing required fields: name, email")
                    return

                response = self.grpc_stub.CreateUser(
                    api_pb2.CreateUserRequest(name=data["name"], email=data["email"])
                )

                self._send_json_response(
                    201,
                    {
                        "user": {
                            "id": response.user.id,
                            "name": response.user.name,
                            "email": response.user.email,
                            "created_at": response.user.created_at,
                        },
                        "message": response.message,
                    },
                )

            else:
                self._send_error(404, "Not found")

        except json.JSONDecodeError:
            self._send_error(400, "Invalid JSON")
        except grpc.RpcError as e:
            self._send_error(500, f"gRPC error: {e.details()}")
        except Exception as e:
            self._send_error(500, f"Internal error: {str(e)}")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        print(f"[HTTP Gateway] {self.address_string()} - {format % args}")


def run_gateway(port=8080):
    server = HTTPServer(("localhost", port), HTTPToGRPCHandler)
    print(f"HTTP to gRPC Gateway running on http://localhost:{port}")
    print("Available endpoints:")
    print("  GET  /health")
    print("  POST /users")
    print("  GET  /users/{id}")
    print("  GET  /users?page=1&page_size=10")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGateway stopping...")
        server.shutdown()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_gateway()
