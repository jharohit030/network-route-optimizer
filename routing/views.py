import heapq
from collections import defaultdict

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Node, Edge, RouteHistory
from .serializers import (
    NodeSerializer,
    EdgeSerializer,
    ShortestRouteRequestSerializer,
    RouteHistorySerializer,
)


# ─── Node endpoints ───

@api_view(['GET', 'POST'])
def node_list_create(request):
    if request.method == 'GET':
        nodes = Node.objects.all()
        serializer = NodeSerializer(nodes, many=True)
        return Response(serializer.data)

    serializer = NodeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def node_delete(request, pk):
    try:
        node = Node.objects.get(pk=pk)
    except Node.DoesNotExist:
        return Response({"error": "Node not found"}, status=status.HTTP_404_NOT_FOUND)
    node.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Edge endpoints ───

@api_view(['GET', 'POST'])
def edge_list_create(request):
    if request.method == 'GET':
        edges = Edge.objects.all()
        serializer = EdgeSerializer(edges, many=True)
        return Response(serializer.data)

    serializer = EdgeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['DELETE'])
def edge_delete(request, pk):
    try:
        edge = Edge.objects.get(pk=pk)
    except Edge.DoesNotExist:
        return Response({"error": "Edge not found"}, status=status.HTTP_404_NOT_FOUND)
    edge.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Shortest Route (Dijkstra) ───

def _dijkstra(source_name, destination_name):
    """Run Dijkstra's algorithm and return (total_latency, path) or None."""
    edges = Edge.objects.select_related('source', 'destination').all()

    graph = defaultdict(list)
    for edge in edges:
        graph[edge.source.name].append((edge.destination.name, edge.latency))

    dist = {source_name: 0.0}
    prev = {}
    visited = set()
    heap = [(0.0, source_name)]

    while heap:
        cost, node = heapq.heappop(heap)
        if node in visited:
            continue
        visited.add(node)

        if node == destination_name:
            break

        for neighbor, latency in graph[node]:
            new_cost = cost + latency
            if neighbor not in dist or new_cost < dist[neighbor]:
                dist[neighbor] = new_cost
                prev[neighbor] = node
                heapq.heappush(heap, (new_cost, neighbor))

    if destination_name not in dist:
        return None

    # Reconstruct path
    path = []
    current = destination_name
    while current is not None:
        path.append(current)
        current = prev.get(current)
    path.reverse()

    return (round(dist[destination_name], 10), path)


@api_view(['POST'])
def shortest_route(request):
    serializer = ShortestRouteRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    source_name = serializer.validated_data['source']
    dest_name = serializer.validated_data['destination']

    # Validate nodes exist
    errors = {}
    try:
        source_node = Node.objects.get(name=source_name)
    except Node.DoesNotExist:
        errors['source'] = f"Node '{source_name}' does not exist."
    try:
        dest_node = Node.objects.get(name=dest_name)
    except Node.DoesNotExist:
        errors['destination'] = f"Node '{dest_name}' does not exist."
    if errors:
        return Response(errors, status=status.HTTP_400_BAD_REQUEST)

    result = _dijkstra(source_name, dest_name)

    if result is None:
        return Response(
            {"error": f"No path exists between {source_name} and {dest_name}"},
            status=status.HTTP_404_NOT_FOUND,
        )

    total_latency, path = result

    # Save to history
    RouteHistory.objects.create(
        source=source_node,
        destination=dest_node,
        total_latency=total_latency,
        path=path,
    )

    return Response({"total_latency": total_latency, "path": path})


# ─── Route History ───

@api_view(['GET'])
def route_history(request):
    qs = RouteHistory.objects.all()

    source = request.query_params.get('source')
    destination = request.query_params.get('destination')
    date_from = request.query_params.get('date_from')
    date_to = request.query_params.get('date_to')
    limit = request.query_params.get('limit')

    if source:
        qs = qs.filter(source__name=source)
    if destination:
        qs = qs.filter(destination__name=destination)
    if date_from:
        qs = qs.filter(created_at__gte=date_from)
    if date_to:
        qs = qs.filter(created_at__lte=date_to)
    if limit:
        try:
            qs = qs[:int(limit)]
        except (ValueError, AssertionError):
            pass

    serializer = RouteHistorySerializer(qs, many=True)
    return Response(serializer.data)
