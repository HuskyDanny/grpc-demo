#!/usr/bin/env python3
"""
Demonstrates where google.protobuf.message.DecodeError can occur in gRPC.
"""
import os
import sys

from google.protobuf.message import DecodeError

sys.path.append(os.path.join(os.path.dirname(__file__), "src", "generated"))

import api_pb2


def demonstrate_decode_errors():
    """Show common DecodeError scenarios."""
    print("=== Protobuf DecodeError Scenarios ===\n")

    # 1. Wrong Message Type
    print("1. Wrong Message Type:")
    try:
        # Create a UserResponse
        user_response = api_pb2.UserResponse(message="Hello")
        serialized = user_response.SerializeToString()
        print(f"   UserResponse serialized: {serialized.hex()}")

        # Try to decode as CreateUserRequest
        api_pb2.CreateUserRequest.FromString(serialized)
        print("   ✅ Decoded successfully (unexpected)")
    except DecodeError as e:
        print(f"   ❌ DecodeError: {e}")
    print()

    # 2. Corrupted/Random Data
    print("2. Random/Corrupted Data:")
    try:
        random_data = b"\xFF\xFE\xFD\xFC\xFB\xFA"
        print(f"   Random data: {random_data.hex()}")
        api_pb2.CreateUserRequest.FromString(random_data)
        print("   ✅ Decoded successfully (unexpected)")
    except DecodeError as e:
        print(f"   ❌ DecodeError: {e}")
    print()

    # 3. Truncated Message
    print("3. Truncated Message:")
    try:
        complete_msg = api_pb2.CreateUserRequest(
            name="John Doe", email="john@example.com"
        )
        complete_data = complete_msg.SerializeToString()
        truncated_data = complete_data[:10]  # Take only first 10 bytes

        print(f"   Complete data ({len(complete_data)} bytes): {complete_data.hex()}")
        print(
            f"   Truncated data ({len(truncated_data)} bytes): {truncated_data.hex()}"
        )

        api_pb2.CreateUserRequest.FromString(truncated_data)
        print("   ✅ Decoded successfully (unexpected)")
    except DecodeError as e:
        print(f"   ❌ DecodeError: {e}")
    print()

    # 4. Invalid Field Encoding
    print("4. Invalid Field Encoding:")
    try:
        # Manually craft invalid protobuf with bad wire type
        invalid_wire = b"\x08\xFF\xFF\xFF\xFF\xFF"  # Field 1, varint type, but too long
        print(f"   Invalid wire format: {invalid_wire.hex()}")
        api_pb2.CreateUserRequest.FromString(invalid_wire)
        print("   ✅ Decoded successfully (unexpected)")
    except DecodeError as e:
        print(f"   ❌ DecodeError: {e}")
    print()

    # 5. Show what valid data looks like
    print("5. Valid Message for Comparison:")
    valid_msg = api_pb2.CreateUserRequest(name="Alice", email="alice@test.com")
    valid_data = valid_msg.SerializeToString()
    print(f"   Valid data: {valid_data.hex()}")

    # Parse it back successfully
    parsed = api_pb2.CreateUserRequest.FromString(valid_data)
    print(f"   ✅ Parsed: name='{parsed.name}', email='{parsed.email}'")


def show_grpc_decode_scenarios():
    """Show where DecodeError happens in gRPC context."""
    print("\n=== gRPC Context DecodeErrors ===\n")

    print("Common places DecodeError occurs in gRPC:")
    print()

    print("1. **Server Side - Request Parsing:**")
    print("   - Client sends corrupted gRPC frame")
    print("   - Network corruption during transmission")
    print("   - Client using different .proto version")
    print("   - Wrong compression/decompression")
    print()

    print("2. **Client Side - Response Parsing:**")
    print("   - Server returns unexpected message type")
    print("   - Server implementation bug corrupts response")
    print("   - Middleware modifies response incorrectly")
    print()

    print("3. **HTTP Gateway - JSON to Protobuf:**")
    print("   - Invalid JSON field types")
    print("   - Missing required fields")
    print("   - Field name mismatches")
    print("   - Enum value out of range")
    print()

    print("4. **Network Issues:**")
    print("   - Partial TCP packet received")
    print("   - HTTP/2 frame corruption")
    print("   - Proxy tampering with binary data")
    print("   - Connection interrupted mid-message")


def show_debugging_tips():
    """Show how to debug DecodeError."""
    print("\n=== Debugging DecodeError ===\n")

    print("🔍 Debugging Steps:")
    print("1. **Log the raw bytes:**")
    print("   try:")
    print("       message = MyMessage.FromString(data)")
    print("   except DecodeError as e:")
    print("       print(f'Raw data: {data.hex()}')")
    print("       print(f'Data length: {len(data)}')")
    print("       print(f'Error: {e}')")
    print()

    print("2. **Check gRPC frame integrity:**")
    print("   if len(data) >= 5:")
    print("       compression = data[0]")
    print("       length = int.from_bytes(data[1:5], 'big')")
    print("       payload = data[5:]")
    print("       print(f'Compression: {compression}')")
    print("       print(f'Expected length: {length}')")
    print("       print(f'Actual payload length: {len(payload)}')")
    print()

    print("3. **Validate message type:**")
    print("   # Make sure you're using the right message class")
    print("   # Check .proto file versions match")
    print()

    print("4. **Test with known good data:**")
    print("   good_msg = MyMessage(field='test')")
    print("   good_data = good_msg.SerializeToString()")
    print("   MyMessage.FromString(good_data)  # Should work")


def create_http_gateway_example():
    """Show DecodeError handling in HTTP gateway context."""
    print("\n=== HTTP Gateway Error Handling ===\n")

    print("In your http_gateway.py, add error handling:")
    print(
        """
def do_POST(self):
    try:
        # Parse JSON
        data = json.loads(post_data.decode())

        # Create protobuf message
        request = api_pb2.CreateUserRequest(
            name=data.get("name", ""),
            email=data.get("email", "")
        )

        # Make gRPC call
        response = self.grpc_stub.CreateUser(request)
    except json.JSONDecodeError as e:
        self._send_error(400, f"Invalid JSON: {e}")
    except DecodeError as e:
        self._send_error(500, f"Protobuf decode error: {e}")
    except grpc.RpcError as e:
        self._send_error(500, f"gRPC error: {e.details()}")
    except Exception as e:
        self._send_error(500, f"Unexpected error: {e}")
"""
    )


if __name__ == "__main__":
    demonstrate_decode_errors()
    show_grpc_decode_scenarios()
    show_debugging_tips()
    create_http_gateway_example()
