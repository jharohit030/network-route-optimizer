# Network Route Optimization API

A Django REST Framework application that models a network of servers (nodes) connected by edges with latency values. It computes the shortest path between any two nodes using **Dijkstra's algorithm** and maintains a query history.

## Setup

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
cd networkrouting

# Install dependencies
pip install django djangorestframework

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start the development server
python manage.py runserver
```

The API will be available at `http://localhost:8000/`.

## API Endpoints

### 1. Add Node

**POST** `/nodes`

```json
{ "name": "ServerA" }
```

Response (201):
```json
{ "id": 1, "name": "ServerA" }
```

### 2. List All Nodes

**GET** `/nodes`

Response (200):
```json
[
  { "id": 1, "name": "ServerA" },
  { "id": 2, "name": "ServerB" }
]
```

### 3. Delete Node

**DELETE** `/nodes/{id}`

Response: 204 No Content

### 4. Add Edge

**POST** `/edges`

```json
{
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

Response (201):
```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

### 5. List All Edges

**GET** `/edges`

### 6. Delete Edge

**DELETE** `/edges/{id}`

### 7. Get Shortest Route

**POST** `/routes/shortest`

```json
{
  "source": "ServerA",
  "destination": "ServerD"
}
```

Response (200):
```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerD"]
}
```

Response (404) when no path exists:
```json
{
  "error": "No path exists between ServerA and ServerD"
}
```

### 8. Get Route Query History

**GET** `/routes/history`

Query Parameters (all optional):
- `source` – filter by source node name
- `destination` – filter by destination node name
- `limit` – max number of records
- `date_from` / `date_to` – filter by timestamp

Response (200):
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerD"],
    "created_at": "2026-02-20T14:32:00Z"
  }
]
```

## Running Tests

```bash
python manage.py test routing
```

## Tech Stack

- Python 3 / Django 5
- Django REST Framework
- SQLite (default)
- Dijkstra's Algorithm for shortest path computation
