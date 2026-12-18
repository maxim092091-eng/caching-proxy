# caching-proxy
A caching proxy is a command-line tool that caches server responses to speed up future requests.

## Features

- Cache GET responses
- Clear all cached responses

## Requirements

- Python 3.10 or later.
- Flask 3.1 or later.
- requests 2.32 or later.
- redis Python package 5.0 or later.
- Redis server at 127.0.0.1:6379 for normal application use.

## Technologies

- Python and Flask for the backend.
- Redis for data storage.
- pytest and fakeredis for testing.

## Installation

### Clone the repository

```console
git clone https://github.com/maxim092091-eng/caching-proxy.git
``` 

### Navigate to the project directory

```console
cd caching-proxy
``` 

### Create a virtual environment

#### Windows (PowerShell)

```powershell
py -m venv .venv
```

#### Linux/macOS

```bash
python3 -m venv .venv
```

### Activate the virtual environment

#### Windows (Powershell)

```powershell
.\.venv\Scripts\Activate.ps1
```

#### Linux/macOS

```bash
source .venv/bin/activate
```

### Install the project

```console
python -m pip install .
```

### Install and start Redis

A Redis server is required for normal application use. Redis runs separately from the Python application.

#### Windows (Powershell)

Before using these commands, install Docker Desktop and make sure it is running.

```powershell
docker run -d --name caching-proxy-redis -p 6379:6379 redis:7
docker exec -it caching-proxy-redis redis-cli ping
```

#### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
redis-cli ping
```

#### macOS

```bash
brew install redis
brew services start redis
redis-cli ping
```

#### Expected response

`PONG` is the response to `redis-cli ping`. It means that Redis is available.

The application expects Redis at `127.0.0.1:6379`.

## Usage

Before using the application, configure Redis.

### Start the caching proxy server

To start the caching proxy server, run:

```console
caching-proxy --port <number> --origin <url>
```

**Example:**

```console
caching-proxy --port 3000 --origin http://something.com
```

**Output:**

```console
Caching proxy server started.
```

### Use the caching proxy

Open a web browser and request a path through the caching proxy:

**Example:**

```text
http://127.0.0.1:3000/some/products
```

### Clear the cache

To clear all cached responses from Redis, run:

```console
caching-proxy --clear-cache
```

**Output:**

```console
Cache cleared successfully.
```

## Project Structure

```
caching-proxy/
├── src/caching_proxy/ 
│   ├── main.py         # CLI entry point
│   ├── cli.py          # argparse
│   ├── exception.py    # Custom exceptions
│   ├── cache.py        # Redis cache operations
│   └── proxy.py        # proxy server and request handling
├── tests/              # pytest tests
├── pyproject.toml      # project configuration and dependencies
├── README.md
└── LICENSE
```

## Tests

Install the test dependencies:

```console
python -m pip install --group dev
```

Run the tests with:

```console
python -m pytest
```

## Reference

This project was built following the [Caching Proxy](https://roadmap.sh/projects/caching-server) project requirements from Roadmap.sh.

## License

This project is licensed under the MIT License.

## Author

Created by [Maxim](https://github.com/maxim092091-eng)