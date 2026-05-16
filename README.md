# Network Route Optimization API

A Django REST Framework application that models a network of servers (nodes) connected by edges with latency values. It computes the shortest path between any two nodes using **Dijkstra's algorithm** and maintains a query history.

---

## Tech Stack

- Python 3.10+
- Django 5.2
- Django REST Framework 3.17
- SQLite (default database)
- Dijkstra's Algorithm for shortest path computation

---

## Project Structure

```
network-route-optimizer/
├── manage.py
├── requirements.txt
├── .gitignore
├── README.md
├── networkrouting/          # Project configuration
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── routing/                 # Main application
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py            # Node, Edge, RouteHistory models
    ├── serializers.py       # DRF serializers with validation
    ├── views.py             # API views + Dijkstra algorithm
    ├── urls.py              # Route definitions
    ├── tests.py             # 28 test cases
    └── migrations/
        ├── __init__.py
        └── 0001_initial.py
```

---

## Setup & Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/network-route-optimizer.git
cd network-route-optimizer
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

**Linux / macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 6: (Optional) Create Admin Superuser

```bash
python manage.py createsuperuser
```

### Step 7: Start the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`
Admin panel at `http://localhost:8000/admin/`

---

## Running Tests

```bash
python manage.py test routing
```

To run with verbose output:
```bash
python manage.py test routing -v2
```

---

## API Endpoints

### 1. Add Node

**POST** `/nodes`

Request:
```json
{ "name": "ServerA" }
```

Response (201 Created):
```json
{ "id": 1, "name": "ServerA" }
```

Errors:
- 400: Name missing or duplicate

---

### 2. List All Nodes

**GET** `/nodes`

Response (200 OK):
```json
[
  { "id": 1, "name": "ServerA" },
  { "id": 2, "name": "ServerB" }
]
```

---

### 3. Delete Node

**DELETE** `/nodes/{id}`

Response: 204 No Content

Errors:
- 404: Node not found

---

### 4. Add Edge

**POST** `/edges`

Request:
```json
{
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

Response (201 Created):
```json
{
  "id": 1,
  "source": "ServerA",
  "destination": "ServerB",
  "latency": 12.5
}
```

Errors:
- 400: Source/destination missing, latency ≤ 0, duplicate edge, nodes not found

---

### 5. List All Edges

**GET** `/edges`

Response (200 OK):
```json
[
  { "id": 1, "source": "ServerA", "destination": "ServerB", "latency": 12.5 }
]
```

---

### 6. Delete Edge

**DELETE** `/edges/{id}`

Response: 204 No Content

Errors:
- 404: Edge not found

---

### 7. Get Shortest Route

**POST** `/routes/shortest`

Request:
```json
{
  "source": "ServerA",
  "destination": "ServerD"
}
```

Response (200 OK):
```json
{
  "total_latency": 23.4,
  "path": ["ServerA", "ServerB", "ServerC", "ServerD"]
}
```

Response (404 Not Found) — when no path exists:
```json
{
  "error": "No path exists between ServerA and ServerD"
}
```

Errors:
- 400: Invalid or non-existent nodes

---

### 8. Get Route Query History

**GET** `/routes/history`

Query Parameters (all optional):
| Parameter | Description |
|-----------|-------------|
| `source` | Filter by source node name |
| `destination` | Filter by destination node name |
| `limit` | Max number of records to return |
| `date_from` | Filter records from this date |
| `date_to` | Filter records until this date |

Example: `/routes/history?source=ServerA&limit=5`

Response (200 OK):
```json
[
  {
    "id": 1,
    "source": "ServerA",
    "destination": "ServerD",
    "total_latency": 23.4,
    "path": ["ServerA", "ServerB", "ServerC", "ServerD"],
    "created_at": "2026-02-20T14:32:00Z"
  }
]
```

---

## Algorithm

The shortest path is computed using **Dijkstra's Algorithm** with a min-heap (priority queue):

1. Build an adjacency list from all edges in the database
2. Use a priority queue to explore nodes in order of cumulative latency
3. Track distances and predecessors for path reconstruction
4. Early exit when destination is reached
5. Reconstruct path by backtracking through predecessors

**Time Complexity:** O((V + E) log V) where V = nodes, E = edges

---

## Example Usage (curl)

```bash
# Add nodes
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerA"}'
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerB"}'
curl -X POST http://localhost:8000/nodes -H "Content-Type: application/json" -d '{"name": "ServerC"}'

# Add edges
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" -d '{"source": "ServerA", "destination": "ServerB", "latency": 10}'
curl -X POST http://localhost:8000/edges -H "Content-Type: application/json" -d '{"source": "ServerB", "destination": "ServerC", "latency": 5}'

# Find shortest route
curl -X POST http://localhost:8000/routes/shortest -H "Content-Type: application/json" -d '{"source": "ServerA", "destination": "ServerC"}'

# View history
curl http://localhost:8000/routes/history
```
