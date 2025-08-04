#!/usr/bin/env python3
"""
Demonstrates how to check for version mismatches in gRPC/protobuf.
"""
import os
import sys

import grpc

sys.path.append(os.path.join(os.path.dirname(__file__), "src", "generated"))

import api_pb2
import api_pb2_grpc


def check_protobuf_versions():
    """Check protobuf library and generated code versions."""
    print("=== Protobuf Version Check ===\n")

    # 1. Protobuf library version
    from google.protobuf import __version__ as pb_version

    print(f"1. Google Protobuf Library Version: {pb_version}")

    # 2. Generated code metadata
    print("2. Generated Code Info:")
    print(f"   - Module: {api_pb2.__name__}")
    print(f"   - File: {api_pb2.__file__}")

    # 3. Proto file descriptor info
    file_desc = api_pb2.DESCRIPTOR
    print("3. Proto File Descriptor:")
    print(f"   - Name: {file_desc.name}")
    print(f"   - Package: {file_desc.package}")
    print(f"   - Syntax: {file_desc.syntax}")

    # 4. Message descriptors
    print("4. Message Types:")
    for msg_type in file_desc.message_types_by_name:
        msg_desc = file_desc.message_types_by_name[msg_type]
        print(f"   - {msg_type}: {len(msg_desc.fields)} fields")
        for field in msg_desc.fields:
            print(f"     • Field {field.number}: {field.name} ({field.type})")

    print()


def check_grpc_versions():
    """Check gRPC library versions."""
    print("=== gRPC Version Check ===\n")

    # 1. gRPC library version
    print(f"1. gRPC Library Version: {grpc.__version__}")

    # 2. Generated gRPC code info
    print("2. Generated gRPC Code:")
    print(f"   - Module: {api_pb2_grpc.__name__}")
    print(f"   - File: {api_pb2_grpc.__file__}")

    # 3. Service descriptor
    service_desc = api_pb2.DESCRIPTOR.services_by_name.get("ApiService")
    if service_desc:
        print("3. Service Descriptor:")
        print(f"   - Service: {service_desc.name}")
        print(f"   - Methods: {len(service_desc.methods)}")
        for method in service_desc.methods:
            print(
                f"     • {method.name}: {method.input_type.name} → "
                f"{method.output_type.name}"
            )

    print()


def detect_version_mismatch_scenarios():
    """Show common version mismatch scenarios."""
    print("=== Version Mismatch Scenarios ===\n")

    scenarios = [
        {
            "title": "1. Proto File Changes",
            "description": "Client and server using different .proto versions",
            "symptoms": [
                "DecodeError: Unknown field numbers",
                "Missing expected fields",
                "Different field types",
                "Enum value out of range",
            ],
            "check": "Compare .proto files between client/server",
        },
        {
            "title": "2. Generated Code Staleness",
            "description": "Proto updated but code not regenerated",
            "symptoms": [
                "AttributeError: field doesn't exist",
                "Wrong field names in code",
                "Missing new message types",
            ],
            "check": "Check file timestamps: .proto vs generated .py",
        },
        {
            "title": "3. Protobuf Library Mismatch",
            "description": "Different protobuf versions on client/server",
            "symptoms": [
                "Serialization format differences",
                "Unknown wire types",
                "Encoding incompatibilities",
            ],
            "check": "Compare google.protobuf.__version__",
        },
        {
            "title": "4. gRPC Library Mismatch",
            "description": "Different gRPC versions",
            "symptoms": [
                "Connection failures",
                "Unknown metadata headers",
                "Feature not supported errors",
            ],
            "check": "Compare grpc.__version__",
        },
    ]

    for scenario in scenarios:
        print(f"{scenario['title']}: {scenario['description']}")
        print("   Symptoms:")
        for symptom in scenario["symptoms"]:
            print(f"     • {symptom}")
        print(f"   How to check: {scenario['check']}")
        print()


def create_version_compatibility_test():
    """Show how to test version compatibility."""
    print("=== Version Compatibility Test ===\n")

    print("Create this test to detect version issues:")
    print(
        """
def test_message_compatibility():
    \"\"\"Test if messages can be serialized/deserialized properly.\"\"\"

    # 1. Test all message types
    test_messages = [
        api_pb2.HealthCheckRequest(),
        api_pb2.CreateUserRequest(name="test", email="test@example.com"),
        api_pb2.GetUserRequest(user_id=1),
        api_pb2.ListUsersRequest(page=1, page_size=10),
    ]

    for msg in test_messages:
        try:
            # Test serialization/deserialization
            serialized = msg.SerializeToString()
            msg_type = type(msg)
            deserialized = msg_type.FromString(serialized)

            print(f"✅ {msg_type.__name__}: OK")

        except Exception as e:
            print(f"❌ {msg_type.__name__}: {e}")

    # 2. Test field compatibility
    user = api_pb2.User(
        id=1,
        name="Test User",
        email="test@example.com",
        created_at=1640995200
    )

    # Check if all expected fields exist
    expected_fields = ['id', 'name', 'email', 'created_at']
    for field in expected_fields:
        if hasattr(user, field):
            print(f"✅ Field '{field}': exists")
        else:
            print(f"❌ Field '{field}': missing")
"""
    )


def show_file_timestamp_check():
    """Show how to check if generated files are up to date."""
    print("\n=== File Timestamp Check ===\n")

    import os
    import time

    proto_file = "proto/api.proto"
    generated_files = ["src/generated/api_pb2.py", "src/generated/api_pb2_grpc.py"]

    print("File modification times:")

    if os.path.exists(proto_file):
        proto_time = os.path.getmtime(proto_file)
        print(f"Proto file: {time.ctime(proto_time)}")

        for gen_file in generated_files:
            if os.path.exists(gen_file):
                gen_time = os.path.getmtime(gen_file)
                print(f"Generated {os.path.basename(gen_file)}: {time.ctime(gen_time)}")

                if gen_time < proto_time:
                    print("   ⚠️  WARNING: Generated file is older than proto!")
                else:
                    print("   ✅ Generated file is up to date")
            else:
                print(f"Generated {gen_file}: ❌ Missing")
    else:
        print(f"Proto file {proto_file}: ❌ Not found")

    print("\nTo regenerate: make proto")


def show_runtime_compatibility_check():
    """Show how to check compatibility at runtime."""
    print("\n=== Runtime Compatibility Check ===\n")

    print("Add this to your server/client startup:")
    print(
        """
def check_compatibility():
    \"\"\"Check version compatibility at startup.\"\"\"

    # 1. Check protobuf version
    from google.protobuf import __version__
    print(f"Protobuf version: {__version__}")

    # 2. Check gRPC version
    import grpc
    print(f"gRPC version: {grpc.__version__}")

    # 3. Test basic message creation
    try:
        msg = api_pb2.HealthCheckRequest()
        serialized = msg.SerializeToString()
        deserialized = api_pb2.HealthCheckRequest.FromString(serialized)
        print("✅ Basic protobuf compatibility: OK")
    except Exception as e:
        print(f"❌ Basic protobuf compatibility: {e}")
        return False

    # 4. Check all expected fields exist
    user = api_pb2.User()
    required_fields = ['id', 'name', 'email', 'created_at']

    for field in required_fields:
        if not hasattr(user, field):
            print(f"❌ Missing field: {field}")
            return False

    print("✅ Field compatibility: OK")
    return True

# Call at startup
if not check_compatibility():
    print("❌ Version compatibility issues detected!")
    sys.exit(1)
"""
    )


if __name__ == "__main__":
    check_protobuf_versions()
    check_grpc_versions()
    detect_version_mismatch_scenarios()
    create_version_compatibility_test()
    show_file_timestamp_check()
    show_runtime_compatibility_check()
