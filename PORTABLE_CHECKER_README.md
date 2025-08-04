# Universal gRPC Project Checker

A portable, project-agnostic tool that can check **any** gRPC Python project for version compatibility, file timestamps, and message validation.

## 🚀 Quick Start

```bash
# Auto-detect everything (works for most projects)
python grpc_project_checker.py

# Specify paths manually
python grpc_project_checker.py --pb2-path path/to/generated --proto-path path/to/protos

# Get JSON output for automation
python grpc_project_checker.py --json
```

## 📋 What It Checks

### 1. **Library Versions**
- ✅ gRPC Python library version
- ✅ Protobuf Python library version
- ❌ Missing dependencies detection

### 2. **File Timestamps**
- ✅ Auto-detects `.proto` files
- ✅ Auto-detects `*_pb2.py` generated files
- ⚠️ Warns if generated files are older than proto files
- 📊 Shows modification times for all files

### 3. **Message Type Testing**
- ✅ Dynamically loads all `*_pb2.py` modules
- ✅ Tests every message type for serialization/deserialization
- ✅ Detects field count and types
- ✅ Tests with sample data when possible
- ❌ Reports any broken message types

### 4. **Service Method Discovery**
- ✅ Auto-detects `*_pb2_grpc.py` service files
- ✅ Lists all servicer methods
- ✅ Confirms client stubs exist
- 📊 Counts total available methods

## 🔧 Usage Examples

### **Typical Project Structures**

```bash
# Standard structure: proto/ and src/generated/
my_project/
├── proto/
│   └── service.proto
└── src/generated/
    ├── service_pb2.py
    └── service_pb2_grpc.py

# Command: python grpc_project_checker.py (auto-detects)
```

```bash
# All in one directory
my_project/
├── service.proto
├── service_pb2.py
└── service_pb2_grpc.py

# Command: python grpc_project_checker.py --pb2-path . --proto-path .
```

```bash
# Custom structure
my_project/
├── protos/
│   └── api.proto
└── generated/
    ├── api_pb2.py
    └── api_pb2_grpc.py

# Command: python grpc_project_checker.py --pb2-path generated --proto-path protos
```

## 📊 Sample Output

```
🔍 gRPC Project Comprehensive Check
========================================
📂 pb2 files path: src/generated  
📂 proto files path: proto

🔍 Library Versions
--------------------
✅ gRPC version: 1.74.0
✅ Protobuf version: 6.31.1

📁 File Timestamps
------------------
📄 Proto files (1):
   api.proto: Mon Aug  4 21:06:49 2025

🐍 Generated files (1):
   ✅ api_pb2.py: Mon Aug  4 21:09:48 2025 (newer)

🧪 Message Type Testing
----------------------
📦 Testing api_pb2.py:
   ✅ CreateUserRequest: OK (0 bytes, 2 fields)
   ✅ GetUserRequest: OK (0 bytes, 1 fields)
   ✅ HealthCheckRequest: OK (0 bytes, 0 fields)
   [... more messages ...]
   🎉 All 8 messages OK

🚀 Service Methods
----------------
📡 api_pb2_grpc.py:
   ✅ ApiServiceServicer: 4 methods
      • CreateUser
      • GetUser  
      • HealthCheck
      • ListUsers
   ✅ ApiServiceStub: client stub

📊 Summary
---------
✅ Messages tested: 8/8 (100.0%)
✅ Service methods: 4

🎉 All checks passed! Project is ready.
```

## 🎯 Auto-Detection Logic

The checker automatically searches these common paths:

**For pb2 files:**
- `src/generated/`
- `generated/`
- `proto/`
- `protos/`
- `grpc_generated/`
- `.` (current directory)

**For proto files:**
- `proto/`
- `protos/`
- `src/proto/`
- `.` (current directory)

## 🚨 Common Issues Detected

| Issue | Detection | Solution |
|-------|-----------|----------|
| **Stale generated files** | `⚠️ api_pb2.py: OLDER` | Regenerate with protoc |
| **Missing dependencies** | `❌ gRPC not installed` | `pip install grpcio grpcio-tools` |
| **Broken messages** | `❌ UserRequest: [error]` | Check proto syntax |
| **No files found** | `❌ No pb2 files found` | Check paths or generate files |

## 🔌 Integration Examples

### **CI/CD Pipeline**
```bash
# In your CI script
python grpc_project_checker.py
if [ $? -ne 0 ]; then
    echo "gRPC compatibility check failed!"
    exit 1
fi
```

### **Pre-commit Hook**
```bash
#!/bin/bash
python grpc_project_checker.py --pb2-path src/generated --proto-path proto
```

### **JSON Output for Automation**
```bash
# Get structured data
python grpc_project_checker.py --json > grpc_check_results.json

# Parse with jq
python grpc_project_checker.py --json | jq '.message_tests.successful_messages'
```

## 📝 Exit Codes

- `0` - All checks passed
- `1` - Errors found (missing files, broken messages, etc.)

## 🎪 Advanced Features

### **Field Analysis**
- Automatically detects field names and counts
- Tests common field patterns (id, name, email, etc.)
- Creates sample instances when possible

### **Dynamic Module Loading**
- Safely loads pb2 modules without import conflicts
- Works with any protobuf-generated Python code
- Handles import errors gracefully

### **Cross-Platform**
- Works on Windows, macOS, Linux
- No external dependencies beyond standard library
- Pure Python implementation

## 🚀 Making It Portable

To use this checker with any gRPC project:

1. **Copy the file**: `grpc_project_checker.py`
2. **Run it**: `python grpc_project_checker.py`
3. **That's it!** Auto-detection handles the rest

No configuration files, no project-specific setup needed!

---

**Perfect for:**
- ✅ New team members validating setup
- ✅ CI/CD pipeline health checks  
- ✅ Debugging version compatibility issues
- ✅ Project documentation and validation
- ✅ Cross-platform development teams