#!/usr/bin/env python3
"""
Universal gRPC Project Version Checker
=====================================
A portable tool that can check any gRPC Python project for version compatibility,
file timestamps, and message type validation.

Usage:
    python grpc_project_checker.py                    # Auto-detect current project
    python grpc_project_checker.py --pb2-path path/   # Specify pb2 files location
    python grpc_project_checker.py --proto-path path/ # Specify proto files location
    python grpc_project_checker.py --help             # Show help
"""
import argparse
import importlib.util
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class GRPCProjectChecker:
    """Universal gRPC project version and compatibility checker."""

    def __init__(
        self, pb2_path: Optional[str] = None, proto_path: Optional[str] = None
    ):
        self.pb2_path = Path(pb2_path) if pb2_path else self._find_pb2_path()
        self.proto_path = Path(proto_path) if proto_path else self._find_proto_path()
        self.loaded_modules = {}
        self.results = {"success": True, "errors": [], "warnings": []}

    def _find_pb2_path(self) -> Optional[Path]:
        """Auto-detect pb2 files location."""
        common_paths = [
            "src/generated",
            "generated",
            "proto",
            "protos",
            "grpc_generated",
            ".",
        ]

        for path_str in common_paths:
            path = Path(path_str)
            if path.exists() and list(path.glob("*_pb2.py")):
                return path
        return None

    def _find_proto_path(self) -> Optional[Path]:
        """Auto-detect proto files location."""
        common_paths = [
            "proto",
            "protos",
            "src/proto",
            ".",
        ]

        for path_str in common_paths:
            path = Path(path_str)
            if path.exists() and list(path.glob("*.proto")):
                return path
        return None

    def _load_pb2_module(self, pb2_file: Path) -> Optional[Any]:
        """Dynamically load a pb2 module."""
        try:
            module_name = pb2_file.stem
            spec = importlib.util.spec_from_file_location(module_name, pb2_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)
                self.loaded_modules[module_name] = module
                return module
        except Exception as e:
            self.results["errors"].append(f"Failed to load {pb2_file}: {e}")
        return None

    def _get_message_classes(self, module: Any) -> List[Tuple[str, Any]]:
        """Extract message classes from a pb2 module."""
        message_classes = []
        for attr_name in dir(module):
            if not attr_name.startswith("_"):
                attr = getattr(module, attr_name)
                if (
                    hasattr(attr, "SerializeToString")
                    and hasattr(attr, "FromString")
                    and callable(attr)
                ):
                    message_classes.append((attr_name, attr))
        return message_classes

    def check_library_versions(self) -> Dict[str, Any]:
        """Check gRPC and protobuf library versions."""
        print("🔍 Library Versions")
        print("-" * 20)

        version_info = {}

        try:
            import grpc

            grpc_version = grpc.__version__
            version_info["grpc"] = grpc_version
            print(f"✅ gRPC version: {grpc_version}")
        except ImportError as e:
            error_msg = f"gRPC not installed: {e}"
            version_info["grpc"] = None
            self.results["errors"].append(error_msg)
            print(f"❌ {error_msg}")

        try:
            from google.protobuf import __version__ as pb_version

            version_info["protobuf"] = pb_version
            print(f"✅ Protobuf version: {pb_version}")
        except ImportError as e:
            error_msg = f"Protobuf not installed: {e}"
            version_info["protobuf"] = None
            self.results["errors"].append(error_msg)
            print(f"❌ {error_msg}")

        print()
        return version_info

    def check_file_timestamps(self) -> Dict[str, Any]:
        """Check if generated files are newer than proto files."""
        print("📁 File Timestamps")
        print("-" * 18)

        timestamp_info = {"proto_files": [], "pb2_files": [], "up_to_date": True}

        # Get proto files
        if self.proto_path and self.proto_path.exists():
            proto_files = list(self.proto_path.glob("*.proto"))
            if proto_files:
                latest_proto_time = max(f.stat().st_mtime for f in proto_files)
                timestamp_info["latest_proto_time"] = latest_proto_time
                timestamp_info["proto_files"] = [str(f) for f in proto_files]
                print(f"📄 Proto files ({len(proto_files)}):")
                for proto_file in proto_files:
                    proto_time = proto_file.stat().st_mtime
                    print(f"   {proto_file.name}: {time.ctime(proto_time)}")
            else:
                print("⚠️  No .proto files found")
                self.results["warnings"].append("No .proto files found")
        else:
            print("⚠️  Proto directory not found")
            self.results["warnings"].append("Proto directory not found")

        # Get pb2 files
        if self.pb2_path and self.pb2_path.exists():
            pb2_files = list(self.pb2_path.glob("*_pb2.py"))
            if pb2_files:
                timestamp_info["pb2_files"] = [str(f) for f in pb2_files]
                print(f"\n🐍 Generated files ({len(pb2_files)}):")

                for pb2_file in pb2_files:
                    pb2_time = pb2_file.stat().st_mtime
                    if "latest_proto_time" in timestamp_info:
                        if pb2_time >= timestamp_info["latest_proto_time"]:
                            status = "✅"
                            age = "newer"
                        else:
                            status = "⚠️"
                            age = "OLDER"
                            timestamp_info["up_to_date"] = False
                            self.results["warnings"].append(
                                f"{pb2_file.name} older than proto files"
                            )
                    else:
                        status = "?"
                        age = "unknown"

                    print(
                        f"   {status} {pb2_file.name}: {time.ctime(pb2_time)} ({age})"
                    )
            else:
                print("❌ No *_pb2.py files found")
                self.results["errors"].append("No generated pb2 files found")
        else:
            print("❌ Generated files directory not found")
            self.results["errors"].append("Generated files directory not found")

        print()
        return timestamp_info

    def test_message_types(self) -> Dict[str, Any]:
        """Test all message types in pb2 files."""
        print("🧪 Message Type Testing")
        print("-" * 22)

        test_results = {"modules": {}, "total_messages": 0, "successful_messages": 0}

        if not self.pb2_path or not self.pb2_path.exists():
            error_msg = "No pb2 path to test"
            self.results["errors"].append(error_msg)
            print(f"❌ {error_msg}")
            return test_results

        pb2_files = list(self.pb2_path.glob("*_pb2.py"))
        if not pb2_files:
            error_msg = "No pb2 files found to test"
            self.results["errors"].append(error_msg)
            print(f"❌ {error_msg}")
            return test_results

        for pb2_file in pb2_files:
            print(f"\n📦 Testing {pb2_file.name}:")
            module = self._load_pb2_module(pb2_file)

            if not module:
                continue

            message_classes = self._get_message_classes(module)
            module_results = {
                "messages": {},
                "total": len(message_classes),
                "successful": 0,
            }

            for class_name, message_class in message_classes:
                try:
                    # Test basic instantiation
                    instance = message_class()

                    # Test serialization
                    serialized = instance.SerializeToString()

                    # Test deserialization
                    message_class.FromString(serialized)

                    # Test with some data if possible
                    fields = self._get_message_fields(instance)
                    test_instance = self._create_test_instance(message_class, fields)
                    if test_instance:
                        test_serialized = test_instance.SerializeToString()
                        message_class.FromString(test_serialized)

                    module_results["messages"][class_name] = {
                        "status": "success",
                        "serialized_size": len(serialized),
                        "fields": fields,
                    }
                    module_results["successful"] += 1
                    test_results["successful_messages"] += 1

                    print(
                        f"   ✅ {class_name}: OK ({len(serialized)} bytes, "
                        f"{len(fields)} fields)"
                    )

                except Exception as e:
                    error_detail = f"{class_name}: {str(e)}"
                    module_results["messages"][class_name] = {
                        "status": "error",
                        "error": str(e),
                    }
                    self.results["errors"].append(
                        f"Message test failed - {error_detail}"
                    )
                    print(f"   ❌ {class_name}: {e}")

            test_results["modules"][pb2_file.name] = module_results
            test_results["total_messages"] += module_results["total"]

            if module_results["successful"] == module_results["total"]:
                print(f"   🎉 All {module_results['total']} messages OK")
            else:
                failed = module_results["total"] - module_results["successful"]
                print(
                    f"   ⚠️  {module_results['successful']}/"
                    f"{module_results['total']} OK ({failed} failed)"
                )

        print()
        return test_results

    def _get_message_fields(self, instance: Any) -> List[str]:
        """Get field names from a message instance."""
        try:
            if hasattr(instance, "DESCRIPTOR"):
                return [field.name for field in instance.DESCRIPTOR.fields]
            else:
                # Fallback: look for common field patterns
                fields = []
                for attr in dir(instance):
                    if not attr.startswith("_") and not callable(
                        getattr(instance, attr, None)
                    ):
                        fields.append(attr)
                return fields
        except Exception:
            return []

    def _create_test_instance(
        self, message_class: Any, fields: List[str]
    ) -> Optional[Any]:
        """Create a test instance with sample data."""
        try:
            kwargs = {}
            for field in fields[:3]:  # Test first 3 fields only
                # Try common field names with appropriate test values
                if "id" in field.lower():
                    kwargs[field] = 12345
                elif "name" in field.lower():
                    kwargs[field] = "Test Name"
                elif "email" in field.lower():
                    kwargs[field] = "test@example.com"
                elif "message" in field.lower():
                    kwargs[field] = "Test message"
                elif "count" in field.lower() or "size" in field.lower():
                    kwargs[field] = 10
                elif "time" in field.lower():
                    kwargs[field] = int(time.time())
                elif field.lower() in ["page", "limit", "offset"]:
                    kwargs[field] = 1
                else:
                    # Try string for unknown fields
                    kwargs[field] = "test"

            return message_class(**kwargs) if kwargs else None
        except Exception:
            return None

    def check_service_methods(self) -> Dict[str, Any]:
        """Check gRPC service methods if grpc files exist."""
        print("🚀 Service Methods")
        print("-" * 16)

        service_info = {"services": {}, "total_methods": 0}

        if not self.pb2_path:
            print("⚠️  No pb2 path specified")
            return service_info

        grpc_files = list(self.pb2_path.glob("*_pb2_grpc.py"))
        if not grpc_files:
            print("ℹ️  No gRPC service files found")
            return service_info

        for grpc_file in grpc_files:
            try:
                module = self._load_pb2_module(grpc_file)
                if not module:
                    continue

                print(f"\n📡 {grpc_file.name}:")
                servicers = [attr for attr in dir(module) if attr.endswith("Servicer")]
                stubs = [attr for attr in dir(module) if attr.endswith("Stub")]

                for servicer_name in servicers:
                    servicer_class = getattr(module, servicer_name)
                    methods = [m for m in dir(servicer_class) if not m.startswith("_")]
                    service_info["services"][servicer_name] = {
                        "methods": methods,
                        "type": "servicer",
                    }
                    service_info["total_methods"] += len(methods)

                    print(f"   ✅ {servicer_name}: {len(methods)} methods")
                    for method in methods:
                        print(f"      • {method}")

                for stub_name in stubs:
                    print(f"   ✅ {stub_name}: client stub")
                    service_info["services"][stub_name] = {"type": "stub"}

            except Exception as e:
                error_msg = f"Failed to check {grpc_file.name}: {e}"
                self.results["errors"].append(error_msg)
                print(f"   ❌ {error_msg}")

        print()
        return service_info

    def run_comprehensive_check(self) -> Dict[str, Any]:
        """Run all checks and return comprehensive results."""
        print("🔍 gRPC Project Comprehensive Check")
        print("=" * 40)
        print(f"📂 pb2 files path: {self.pb2_path}")
        print(f"📂 proto files path: {self.proto_path}")
        print()

        results = {
            "paths": {
                "pb2_path": str(self.pb2_path) if self.pb2_path else None,
                "proto_path": str(self.proto_path) if self.proto_path else None,
            },
            "library_versions": self.check_library_versions(),
            "file_timestamps": self.check_file_timestamps(),
            "message_tests": self.test_message_types(),
            "service_methods": self.check_service_methods(),
            "summary": self.results,
        }

        # Print summary
        print("📊 Summary")
        print("-" * 9)

        if results["message_tests"]["total_messages"] > 0:
            success_rate = (
                results["message_tests"]["successful_messages"]
                / results["message_tests"]["total_messages"]
            ) * 100
            success_msg = results["message_tests"]["successful_messages"]
            total_msg = results["message_tests"]["total_messages"]
            print(
                f"✅ Messages tested: {success_msg}/{total_msg} "
                f"({success_rate:.1f}%)"
            )

        if results["service_methods"]["total_methods"] > 0:
            print(f"✅ Service methods: {results['service_methods']['total_methods']}")

        if self.results["errors"]:
            print(f"❌ Errors: {len(self.results['errors'])}")
            for error in self.results["errors"][:3]:  # Show first 3
                print(f"   • {error}")
            if len(self.results["errors"]) > 3:
                print(f"   ... and {len(self.results['errors']) - 3} more")

        if self.results["warnings"]:
            print(f"⚠️  Warnings: {len(self.results['warnings'])}")
            for warning in self.results["warnings"][:3]:
                print(f"   • {warning}")

        overall_success = (
            len(self.results["errors"]) == 0
            and results["message_tests"]["total_messages"] > 0
            and results["message_tests"]["successful_messages"]
            == results["message_tests"]["total_messages"]
        )

        if overall_success:
            print("\n🎉 All checks passed! Project is ready.")
        else:
            print("\n⚠️  Some issues found. Check details above.")

        return results


def main():
    parser = argparse.ArgumentParser(
        description="Universal gRPC Project Version Checker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python grpc_project_checker.py                    # Auto-detect current project
  python grpc_project_checker.py --pb2-path src/gen # Specify pb2 location
  python grpc_project_checker.py --proto-path proto # Specify proto location
  python grpc_project_checker.py --pb2-path . --proto-path . # Both in current dir
        """,
    )

    parser.add_argument(
        "--pb2-path", help="Path to directory containing *_pb2.py files"
    )
    parser.add_argument(
        "--proto-path", help="Path to directory containing *.proto files"
    )
    parser.add_argument("--json", action="store_true", help="Output results as JSON")

    args = parser.parse_args()

    checker = GRPCProjectChecker(args.pb2_path, args.proto_path)
    results = checker.run_comprehensive_check()

    if args.json:
        import json

        print(json.dumps(results, indent=2, default=str))

    # Exit with error code if there were errors
    sys.exit(0 if len(checker.results["errors"]) == 0 else 1)


if __name__ == "__main__":
    main()
