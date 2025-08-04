# gRPC Python Demo

A simple gRPC server and client implementation in Python demonstrating HTTP-like API endpoints using Protocol Buffers.

## Features

The API service provides these HTTP-like endpoints via gRPC:

- `GET /health` - Health check endpoint
- `POST /users` - Create a new user  
- `GET /users/{id}` - Get user by ID
- `GET /users` - List users with pagination

## Project Structure

```
grpc_project/
├── proto/
│   └── api.proto           # Protocol buffer definitions
├── src/
│   ├── generated/          # Auto-generated gRPC code
│   ├── server.py          # gRPC server implementation
│   ├── client.py          # gRPC client implementation
│   └── http_gateway.py    # HTTP to gRPC gateway
├── test_demo.py           # Complete gRPC demo test script
├── test_http.py           # HTTP gateway test with curl
├── check_versions.py      # Version compatibility checker
├── frame_demo.py          # gRPC protocol internals demo
├── decode_error_demo.py   # DecodeError scenarios demo
├── pyproject.toml         # Python project configuration
└── Makefile              # Development commands
```

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install grpcio grpcio-tools
   ```

2. **Generate gRPC code from proto file:**
   ```bash
   make proto
   ```

3. **Run the complete demo:**
   ```bash
   python test_demo.py
   ```

4. **Test with HTTP/REST calls using curl:**
   ```bash
   python test_http.py
   ```

5. **Or run services manually:**
   
   Terminal 1 (gRPC Server):
   ```bash
   python src/server.py
   ```
   
   Terminal 2 (HTTP Gateway):
   ```bash
   python src/http_gateway.py
   ```
   
   Terminal 3 (Test with curl):
   ```bash
   # Health check
   curl http://localhost:8080/health
   
   # Create user
   curl -X POST -H "Content-Type: application/json" \
     -d '{"name": "John Doe", "email": "john@example.com"}' \
     http://localhost:8080/users
   
   # Get user by ID
   curl http://localhost:8080/users/1
   
   # List users
   curl http://localhost:8080/users
   ```

## Development Commands

```bash
make install    # Install project in development mode
make proto      # Generate Python code from proto files
make server     # Run the gRPC server directly
make client     # Run the gRPC client directly
make gateway    # Run the HTTP to gRPC gateway
make check      # Check version compatibility
make test       # Run tests
make fmt        # Format code with black and ruff
make lint       # Lint code
make clean      # Clean generated files
```

## API Methods

### Health Check
- **Method:** `HealthCheck`
- **Request:** `HealthCheckRequest` (empty)
- **Response:** `HealthCheckResponse` with status and message

### Create User
- **Method:** `CreateUser` 
- **Request:** `CreateUserRequest` with name and email
- **Response:** `UserResponse` with created user data

### Get User
- **Method:** `GetUser`
- **Request:** `GetUserRequest` with user_id
- **Response:** `UserResponse` with user data or error

### List Users
- **Method:** `ListUsers`
- **Request:** `ListUsersRequest` with page and page_size
- **Response:** `ListUsersResponse` with users array and total_count

## Demo Scripts & Utilities

### **Main Demos**
| Script | Purpose | When to Use | Runtime |
|--------|---------|-------------|---------|
| `test_demo.py` | **Complete gRPC Demo** | First time setup, learning gRPC basics | ~30s |
| `test_http.py` | **HTTP Gateway Demo** | Want to use curl/REST with gRPC | ~45s |
| `check_versions.py` | **Version Compatibility** | Check setup, debug issues | ~5s |

### **Learning & Debugging**
| Script | Purpose | When to Use | Runtime |
|--------|---------|-------------|---------|
| `frame_demo.py` | **Protocol Internals** | Learn gRPC wire format, binary frames | ~1min |
| `decode_error_demo.py` | **Error Scenarios** | Debug DecodeError issues | ~1min |

### **Quick Reference Commands**

```bash
# 🚀 First time? Start here:
python test_demo.py              # Complete gRPC walkthrough

# 🌐 Want HTTP/REST access?
python test_http.py              # Use curl with gRPC

# 🔍 Check if everything works:
make check                       # Version compatibility check

# 🧠 Learn the internals:
python frame_demo.py             # gRPC binary protocol
python decode_error_demo.py      # Common error scenarios

# 🛠️ Development workflow:
make proto && make check         # After changing .proto files
```

### **Version Compatibility Checking**

The project includes comprehensive version checking to prevent common gRPC issues:

```bash
# Quick version check
make check

# Detailed diagnostics
python check_versions.py
```

**What gets checked:**
- ✅ gRPC and Protobuf library versions
- ✅ Generated files are newer than .proto files
- ✅ All message types can serialize/deserialize
- ✅ All service methods are present
- ✅ Complex message compatibility

**Sample output:**
```
🔍 Version Compatibility Check
========================================
✅ gRPC version: 1.74.0
✅ Protobuf version: 6.31.1

📁 File Status:
✅ api_pb2.py: newer than proto
✅ api_pb2_grpc.py: newer than proto

🧪 Generated Code Test:
✅ HealthCheckRequest: serialization OK
✅ CreateUserRequest: serialization OK
[...all tests pass...]

🎉 All version checks passed!
```

### **Common Issues & Solutions**

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Stale generated code** | AttributeError, wrong fields | `make proto` |
| **Version mismatch** | DecodeError, connection issues | `make check` then fix versions |
| **Missing dependencies** | Import errors | `pip install grpcio grpcio-tools` |
| **Proto file changes** | Unexpected behavior | `make proto && make check` |

## gRPC Concepts Demonstrated

- **Protocol Buffers**: Structured data serialization with binary wire format
- **Service Definition**: RPC service interface in `.proto` files
- **Code Generation**: Auto-generating client/server stubs from proto
- **Unary RPCs**: Simple request-response pattern (all demos use this)
- **HTTP/2 Transport**: Binary framing over HTTP/2 (shown in frame_demo.py)
- **Error Handling**: gRPC status codes and proper error propagation
- **Message Framing**: 5-byte gRPC frame prefix for message boundaries
- **Version Compatibility**: Ensuring client/server proto compatibility
- **HTTP Gateway Pattern**: REST-to-gRPC translation for web clients