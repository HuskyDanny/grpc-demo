#!/usr/bin/env python3
"""
Demonstrates raw gRPC protocol details and low-level connection inspection.
"""
import logging
import os
import sys

import grpc

sys.path.append(os.path.join(os.path.dirname(__file__), "src", "generated"))

import api_pb2
import api_pb2_grpc


def inspect_grpc_internals():
    """Show gRPC protocol internals and connection details."""
    print("=== gRPC Raw Protocol Inspection ===\n")

    # Enable detailed gRPC logging
    logging.basicConfig(level=logging.DEBUG)

    # Create channel with detailed logging
    options = [
        ("grpc.keepalive_time_ms", 10000),
        ("grpc.keepalive_timeout_ms", 5000),
        ("grpc.keepalive_permit_without_calls", True),
        ("grpc.http2.max_pings_without_data", 0),
        ("grpc.http2.min_time_between_pings_ms", 10000),
        ("grpc.http2.min_ping_interval_without_data_ms", 300000),
    ]

    print("1. Channel Configuration:")
    print("   Target: localhost:50051")
    print("   Transport: HTTP/2 over TCP")
    print(f"   Options: {options}\n")

    with grpc.insecure_channel("localhost:50051", options=options) as channel:
        stub = api_pb2_grpc.ApiServiceStub(channel)

        print("2. Connection Details:")
        print(f"   Channel state: {channel.get_state()}")

        # Wait for connection
        try:
            grpc.channel_ready_future(channel).result(timeout=5)
            print(f"   Connection ready: {channel.get_state()}")
        except grpc.FutureTimeoutError:
            print("   Connection timeout")
            return

        print("\n3. Message Serialization:")
        # Create a request
        request = api_pb2.HealthCheckRequest()
        print(f"   Request type: {type(request)}")
        print(f"   Serialized size: {request.ByteSize()} bytes")
        print(f"   Serialized data: {request.SerializeToString()}")

        print("\n4. gRPC Method Call Details:")
        method_name = "/api.ApiService/HealthCheck"
        print(f"   Full method path: {method_name}")
        print("   HTTP/2 headers would include:")
        print("     :method = POST")
        print(f"     :path = {method_name}")
        print("     :scheme = http")
        print("     :authority = localhost:50051")
        print("     content-type = application/grpc+proto")

        print("\n5. Making Request and Inspecting Response:")
        try:
            # Make the call
            response = stub.HealthCheck(request)

            print(f"   Response type: {type(response)}")
            print(f"   Response data: {response}")
            print(f"   Serialized response size: {response.ByteSize()} bytes")
            print(f"   Serialized response: {response.SerializeToString()}")

        except grpc.RpcError as e:
            print(f"   gRPC Error: {e}")
            print(f"   Status code: {e.code()}")
            print(f"   Details: {e.details()}")
            print(f"   Metadata: {e.initial_metadata()}")

        print("\n6. Protocol Buffer Wire Format:")
        user_request = api_pb2.CreateUserRequest(
            name="Test User", email="test@example.com"
        )
        wire_data = user_request.SerializeToString()
        print("   CreateUserRequest wire format:")
        print(f"   Hex: {wire_data.hex()}")
        print(f"   Binary length: {len(wire_data)} bytes")

        # Show field encoding
        print("   Field encoding breakdown:")
        print("     name field (tag 1): encoded in wire format")
        print("     email field (tag 2): encoded in wire format")

        print("\n7. gRPC Status Codes:")
        status_codes = [
            ("OK", 0),
            ("CANCELLED", 1),
            ("UNKNOWN", 2),
            ("INVALID_ARGUMENT", 3),
            ("DEADLINE_EXCEEDED", 4),
            ("NOT_FOUND", 5),
            ("ALREADY_EXISTS", 6),
            ("PERMISSION_DENIED", 7),
            ("UNAUTHENTICATED", 16),
        ]

        for name, code in status_codes:
            print(f"     {name}: {code}")


def show_http2_frame_structure():
    """Show HTTP/2 frame structure used by gRPC."""
    print("\n=== HTTP/2 Frame Structure for gRPC ===\n")

    print("HTTP/2 DATA Frame Format:")
    print("┌─────────────────────────────────────┐")
    print("│ Length (24 bits) │ Type │ Flags │ R │")
    print("├─────────────────────────────────────┤")
    print("│        Stream Identifier (31)      │")
    print("├─────────────────────────────────────┤")
    print("│              Payload                │")
    print("└─────────────────────────────────────┘")

    print("\ngRPC Message in HTTP/2 DATA Frame:")
    print("┌─────────────────────────────────────┐")
    print("│ C │    Message Length (4 bytes)    │  <- gRPC framing")
    print("├─────────────────────────────────────┤")
    print("│         Protobuf Message            │  <- serialized data")
    print("└─────────────────────────────────────┘")
    print("C = Compression flag (1 byte)")

    print("\nHTTP/2 HEADERS Frame (for gRPC metadata):")
    print("Contains:")
    print("  - :method = POST")
    print("  - :path = /package.Service/Method")
    print("  - content-type = application/grpc+proto")
    print("  - grpc-timeout, grpc-encoding, etc.")


def main():
    print("Starting gRPC server for inspection...")
    import subprocess
    import time

    # Start server
    server_process = subprocess.Popen([sys.executable, "src/server.py"])
    time.sleep(2)

    try:
        inspect_grpc_internals()
        show_http2_frame_structure()

        print("\n=== Raw Protocol Summary ===")
        print("1. TCP connection established to server:port")
        print("2. HTTP/2 connection negotiation")
        print("3. gRPC method calls sent as HTTP/2 POST requests")
        print("4. Request/response data is protobuf-serialized")
        print("5. gRPC adds 5-byte prefix: [compression][length]")
        print("6. HTTP/2 frames carry the gRPC messages")
        print("7. Connection can multiplex multiple RPC calls")
        print("8. Server sends gRPC status in HTTP/2 trailers")

    finally:
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()


if __name__ == "__main__":
    main()
