# Distributed Rate Limiter

## Overview
This project implements a distributed rate limiter suitable for controlling access to APIs and services in a production environment. It ensures that requests are processed without overwhelming the system, preventing abuse and ensuring fair usage.

## Features
- **Distributed Architecture**: Built to work across multiple instances to provide consistent rate limiting.
- **Configurable Limits**: Easily adjustable rate limits according to user, endpoint, or global settings.
- **Multiple Backends Supported**: Can be configured to use various storages like Redis, MongoDB, etc.
- **High Performance**: Designed to handle thousands of requests per second with minimal latency.

## Installation
You can install the rate limiter using the following command:

```bash
pip install rate-limiter
```

## Usage
To use the rate limiter, you can start by creating an instance of the rate limiter and configuring the limits:

```python
from rate_limiter import RateLimiter

limiter = RateLimiter(max_requests=10, period=60)  # 10 requests per minute

@limiter.limit
def my_api_function():
    # Your API logic here
    pass
```

## Configuration
The rate limiter can be configured using environment variables or a configuration file.

Example of configuration file (config.yaml):
```yaml
rate_limiter:
  max_requests: 100
  period: 3600  # 100 requests per hour
  storage:
    type: redis
    host: redis-server
    port: 6379
```

## Example
Here is an example of how to implement the rate limiter in a Flask app:

```python
from flask import Flask
from rate_limiter import RateLimiter

app = Flask(__name__)
limiter = RateLimiter(max_requests=5, period=10)  # 5 requests every 10 seconds

@app.route('/api/resource')
@limiter.limit
def resource():
    return "This is a rate-limited resource."

if __name__ == '__main__':
    app.run(debug=True)
```

## Contribution
Contributions are welcome! Please feel free to submit a pull request or open an issue.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.

## Contact
For any inquiries or support, please contact [amritesh09](https://github.com/amritesh09).