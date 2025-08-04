#!/usr/bin/env python3
"""
Simple version compatibility checker for gRPC project.
"""
import sys
import time
from pathlib import Path


def check_versions():
    """Check all version compatibility."""
    print("🔍 Version Compatibility Check")
    print("=" * 40)

    # 1. Library versions
    try:
        import grpc
        from google.protobuf import __version__ as pb_version

        print(f"✅ gRPC version: {grpc.__version__}")
        print(f"✅ Protobuf version: {pb_version}")
    except ImportError as e:
        print(f"❌ Library import failed: {e}")
        return False

    # 2. File timestamps
    print("\n📁 File Status:")
    proto_file = Path("proto/api.proto")
    gen_files = [
        Path("src/generated/api_pb2.py"),
        Path("src/generated/api_pb2_grpc.py"),
    ]

    if not proto_file.exists():
        print(f"❌ Proto file missing: {proto_file}")
        return False

    proto_time = proto_file.stat().st_mtime
    print(f"📄 Proto file: {time.ctime(proto_time)}")

    for gen_file in gen_files:
        if gen_file.exists():
            gen_time = gen_file.stat().st_mtime
            status = "✅" if gen_time >= proto_time else "⚠️"
            age = "newer" if gen_time >= proto_time else "OLDER"
            print(f"{status} {gen_file.name}: {time.ctime(gen_time)} ({age})")
        else:
            print(f"❌ Missing: {gen_file}")
            return False

    # 3. Generated code test
    print("\n🧪 Generated Code Test:")
    sys.path.append("src/generated")

    try:
        import api_pb2
        import api_pb2_grpc

        # Test message types
        messages = [
            ("HealthCheckRequest", api_pb2.HealthCheckRequest),
            ("CreateUserRequest", api_pb2.CreateUserRequest),
            ("User", api_pb2.User),
            ("UserResponse", api_pb2.UserResponse),
        ]

        for name, msg_class in messages:
            try:
                msg = msg_class()
                data = msg.SerializeToString()
                parsed = msg_class.FromString(data)
                print(f"✅ {name}: serialization OK")
            except Exception as e:
                print(f"❌ {name}: {e}")
                return False

        # Test service classes
        if hasattr(api_pb2_grpc, "ApiServiceServicer"):
            servicer = api_pb2_grpc.ApiServiceServicer
            methods = [m for m in dir(servicer) if not m.startswith("_")]
            expected_methods = ["CreateUser", "GetUser", "HealthCheck", "ListUsers"]

            for method in expected_methods:
                if method in methods:
                    print(f"✅ Service method: {method}")
                else:
                    print(f"❌ Missing method: {method}")
                    return False
        else:
            print("❌ ApiServiceServicer not found")
            return False

    except ImportError as e:
        print(f"❌ Generated code import failed: {e}")
        return False

    # 4. Compatibility test
    print("\n🔄 Full Compatibility Test:")
    try:
        # Create a complex message
        user = api_pb2.User(
            id=123,
            name="Test User",
            email="test@example.com",
            created_at=int(time.time()),
        )

        # Test in UserResponse
        response = api_pb2.UserResponse(user=user, message="Test successful")

        # Serialize and deserialize
        data = response.SerializeToString()
        parsed = api_pb2.UserResponse.FromString(data)

        print(f"✅ Complex message test: {len(data)} bytes")
        print(f"✅ Parsed user: {parsed.user.name} ({parsed.user.email})")
        print(f"✅ Message: {parsed.message}")

    except Exception as e:
        print(f"❌ Compatibility test failed: {e}")
        return False

    print("\n🎉 All version checks passed!")
    return True


def show_fix_commands():
    """Show commands to fix version issues."""
    print("\n🔧 If you see issues, try:")
    print("   make proto          # Regenerate protobuf code")
    print("   pip install --upgrade grpcio grpcio-tools")
    print("   python test_demo.py # Test full system")


if __name__ == "__main__":
    success = check_versions()
    if not success:
        show_fix_commands()
        sys.exit(1)
    else:
        print("\n✨ Your gRPC setup is ready to use!")
