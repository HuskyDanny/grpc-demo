#!/usr/bin/env python3
"""
Demonstrates gRPC frame structure with real examples.
"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "src", "generated"))

import api_pb2


def analyze_grpc_frame():
    """Show actual gRPC frame construction."""
    print("=== gRPC Frame Analysis ===\n")

    # Example 1: Empty HealthCheckRequest
    print("1. HealthCheckRequest (empty message):")
    health_request = api_pb2.HealthCheckRequest()
    protobuf_data = health_request.SerializeToString()

    print(f"   Protobuf data: {protobuf_data}")
    print(f"   Protobuf length: {len(protobuf_data)} bytes")
    print(f"   Protobuf hex: {protobuf_data.hex()}")

    # Construct gRPC frame
    compression_flag = b"\x00"  # No compression
    message_length = len(protobuf_data).to_bytes(4, "big")  # Big-endian 4 bytes
    grpc_frame = compression_flag + message_length + protobuf_data

    print(f"   gRPC frame: {grpc_frame}")
    print(f"   Frame hex: {grpc_frame.hex()}")
    print("   Frame breakdown:")
    print(f"     Compression: {compression_flag.hex()} (no compression)")
    print(f"     Length: {message_length.hex()} ({len(protobuf_data)} bytes)")
    print(f"     Data: {protobuf_data.hex()} (protobuf)")
    print()

    # Example 2: CreateUserRequest with data
    print("2. CreateUserRequest (with data):")
    user_request = api_pb2.CreateUserRequest(name="John Doe", email="john@example.com")
    protobuf_data = user_request.SerializeToString()

    print("   Message: name='John Doe', email='john@example.com'")
    print(f"   Protobuf length: {len(protobuf_data)} bytes")
    print(f"   Protobuf hex: {protobuf_data.hex()}")

    # Construct gRPC frame
    compression_flag = b"\x00"
    message_length = len(protobuf_data).to_bytes(4, "big")
    grpc_frame = compression_flag + message_length + protobuf_data

    print(f"   gRPC frame hex: {grpc_frame.hex()}")
    print("   Frame breakdown:")
    print(f"     Compression: {compression_flag.hex()}")
    print(f"     Length: {message_length.hex()} ({len(protobuf_data)} bytes)")
    print(f"     Data: {protobuf_data.hex()}")
    print()

    # Example 3: Show protobuf field encoding
    print("3. Protobuf Wire Format Analysis:")
    print("   CreateUserRequest fields:")
    print("     name (field 1, string): Tag = 0x0A")
    print("     email (field 2, string): Tag = 0x12")

    # Parse the wire format manually (simplified)
    data = protobuf_data
    pos = 0
    while pos < len(data):
        if pos < len(data):
            tag_byte = data[pos]
            field_num = tag_byte >> 3
            wire_type = tag_byte & 0x07
            pos += 1

            if wire_type == 2:  # Length-delimited (string)
                length = data[pos]
                pos += 1
                value = data[pos : pos + length].decode("utf-8")
                pos += length

                field_name = (
                    "name"
                    if field_num == 1
                    else "email" if field_num == 2 else f"field_{field_num}"
                )
                print(
                    f"     Field {field_num} ({field_name}): '{value}' "
                    f"(length: {length})"
                )

    print()

    # Example 4: Compressed frame
    print("4. Compressed Frame Example:")
    import gzip

    compressed_data = gzip.compress(protobuf_data)

    compression_flag = b"\x01"  # gzip compression
    message_length = len(compressed_data).to_bytes(4, "big")
    compressed_frame = compression_flag + message_length + compressed_data

    print(f"   Original size: {len(protobuf_data)} bytes")
    print(f"   Compressed size: {len(compressed_data)} bytes")
    print(f"   Compression ratio: {len(compressed_data)/len(protobuf_data):.2f}")
    print(f"   Compressed frame hex: {compressed_frame.hex()}")
    print("   Frame breakdown:")
    print(f"     Compression: {compression_flag.hex()} (gzip)")
    print(f"     Length: {message_length.hex()} ({len(compressed_data)} bytes)")
    print(f"     Data: {compressed_data.hex()[:40]}... (compressed)")


def show_frame_in_context():
    """Show how frames fit into HTTP/2."""
    print("\n=== gRPC Frame in HTTP/2 Context ===\n")

    print("HTTP/2 DATA Frame containing gRPC message:")
    print("┌─────────────────────────────────────────────┐")
    print("│              HTTP/2 Header                  │")
    print("│ Length: 0x17 | Type: DATA | Flags | Stream │")
    print("├─────────────────────────────────────────────┤")
    print("│                gRPC Frame                   │")
    print("│ ┌─────┬─────────────┬─────────────────────┐ │")
    print("│ │ 0x00│ 0x00000012  │   Protobuf Data     │ │")
    print("│ │ ^   │ ^           │   (18 bytes)        │ │")
    print("│ │ No  │ Message     │                     │ │")
    print("│ │Comp │ Length      │                     │ │")
    print("│ └─────┴─────────────┴─────────────────────┘ │")
    print("└─────────────────────────────────────────────┘")

    print("\nMultiple gRPC messages in same HTTP/2 stream:")
    print("┌─────────────────────────────────────────────┐")
    print("│ HTTP/2 DATA Frame 1: gRPC Request          │")
    print("├─────────────────────────────────────────────┤")
    print("│ HTTP/2 DATA Frame 2: gRPC Response         │")
    print("└─────────────────────────────────────────────┘")


if __name__ == "__main__":
    analyze_grpc_frame()
    show_frame_in_context()

    print("\n=== Summary ===")
    print("The gRPC frame is the 5-byte wrapper that:")
    print("1. Indicates if the message is compressed")
    print("2. Specifies the exact length of protobuf data")
    print("3. Allows proper message boundary detection")
    print("4. Enables streaming and multiplexing")
    print("5. Works within HTTP/2 DATA frames")
