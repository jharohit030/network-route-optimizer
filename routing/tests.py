from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Node, Edge, RouteHistory


class NodeAPITests(APITestCase):
    """Tests for POST /nodes, GET /nodes, DELETE /nodes/{id}"""

    def test_create_node(self):
        response = self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'ServerA')
        self.assertIn('id', response.data)

    def test_create_node_missing_name(self):
        response = self.client.post('/nodes', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_duplicate_node(self):
        self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        response = self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_nodes(self):
        self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        self.client.post('/nodes', {'name': 'ServerB'}, format='json')
        response = self.client.get('/nodes')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_delete_node(self):
        res = self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        node_id = res.data['id']
        response = self.client.delete(f'/nodes/{node_id}')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Node.objects.count(), 0)

    def test_delete_nonexistent_node(self):
        response = self.client.delete('/nodes/999')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class EdgeAPITests(APITestCase):
    """Tests for POST /edges, GET /edges, DELETE /edges/{id}"""

    def setUp(self):
        self.client.post('/nodes', {'name': 'ServerA'}, format='json')
        self.client.post('/nodes', {'name': 'ServerB'}, format='json')

    def test_create_edge(self):
        response = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 10.5
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['source'], 'ServerA')
        self.assertEqual(response.data['destination'], 'ServerB')
        self.assertEqual(response.data['latency'], 10.5)

    def test_create_edge_missing_fields(self):
        response = self.client.post('/edges', {'source': 'ServerA'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_edge_nonexistent_node(self):
        response = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'NonExistent',
            'latency': 5.0
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_edge_negative_latency(self):
        response = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': -1.0
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_edge_zero_latency(self):
        response = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 0
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_duplicate_edge(self):
        self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 10.5
        }, format='json')
        response = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 20.0
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_edges(self):
        self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 10.5
        }, format='json')
        response = self.client.get('/edges')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_delete_edge(self):
        res = self.client.post('/edges', {
            'source': 'ServerA',
            'destination': 'ServerB',
            'latency': 10.5
        }, format='json')
        edge_id = res.data['id']
        response = self.client.delete(f'/edges/{edge_id}')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Edge.objects.count(), 0)

    def test_delete_nonexistent_edge(self):
        response = self.client.delete('/edges/999')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class ShortestRouteAPITests(APITestCase):
    """Tests for POST /routes/shortest"""

    def setUp(self):
        # Create nodes
        self.client.post('/nodes', {'name': 'A'}, format='json')
        self.client.post('/nodes', {'name': 'B'}, format='json')
        self.client.post('/nodes', {'name': 'C'}, format='json')
        self.client.post('/nodes', {'name': 'D'}, format='json')
        # Create edges: A->B(10), B->C(5), A->C(20), C->D(8)
        self.client.post('/edges', {'source': 'A', 'destination': 'B', 'latency': 10}, format='json')
        self.client.post('/edges', {'source': 'B', 'destination': 'C', 'latency': 5}, format='json')
        self.client.post('/edges', {'source': 'A', 'destination': 'C', 'latency': 20}, format='json')
        self.client.post('/edges', {'source': 'C', 'destination': 'D', 'latency': 8}, format='json')

    def test_shortest_route_found(self):
        response = self.client.post('/routes/shortest', {
            'source': 'A',
            'destination': 'D'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['path'], ['A', 'B', 'C', 'D'])
        self.assertEqual(response.data['total_latency'], 23.0)

    def test_shortest_route_direct(self):
        response = self.client.post('/routes/shortest', {
            'source': 'A',
            'destination': 'B'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['path'], ['A', 'B'])
        self.assertEqual(response.data['total_latency'], 10.0)

    def test_shortest_route_no_path(self):
        response = self.client.post('/routes/shortest', {
            'source': 'D',
            'destination': 'A'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('error', response.data)

    def test_shortest_route_nonexistent_source(self):
        response = self.client.post('/routes/shortest', {
            'source': 'NonExistent',
            'destination': 'A'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_shortest_route_nonexistent_destination(self):
        response = self.client.post('/routes/shortest', {
            'source': 'A',
            'destination': 'NonExistent'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_shortest_route_missing_fields(self):
        response = self.client.post('/routes/shortest', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_shortest_route_saves_to_history(self):
        self.client.post('/routes/shortest', {
            'source': 'A',
            'destination': 'D'
        }, format='json')
        self.assertEqual(RouteHistory.objects.count(), 1)
        history = RouteHistory.objects.first()
        self.assertEqual(history.source.name, 'A')
        self.assertEqual(history.destination.name, 'D')
        self.assertEqual(history.total_latency, 23.0)

    def test_no_path_does_not_save_history(self):
        self.client.post('/routes/shortest', {
            'source': 'D',
            'destination': 'A'
        }, format='json')
        self.assertEqual(RouteHistory.objects.count(), 0)


class RouteHistoryAPITests(APITestCase):
    """Tests for GET /routes/history"""

    def setUp(self):
        self.client.post('/nodes', {'name': 'A'}, format='json')
        self.client.post('/nodes', {'name': 'B'}, format='json')
        self.client.post('/nodes', {'name': 'C'}, format='json')
        self.client.post('/edges', {'source': 'A', 'destination': 'B', 'latency': 5}, format='json')
        self.client.post('/edges', {'source': 'B', 'destination': 'C', 'latency': 3}, format='json')
        # Generate history entries
        self.client.post('/routes/shortest', {'source': 'A', 'destination': 'B'}, format='json')
        self.client.post('/routes/shortest', {'source': 'A', 'destination': 'C'}, format='json')

    def test_get_all_history(self):
        response = self.client.get('/routes/history')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_by_source(self):
        response = self.client.get('/routes/history', {'source': 'A'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_by_destination(self):
        response = self.client.get('/routes/history', {'destination': 'B'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_by_limit(self):
        response = self.client.get('/routes/history', {'limit': 1})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_history_fields(self):
        response = self.client.get('/routes/history')
        entry = response.data[0]
        self.assertIn('id', entry)
        self.assertIn('source', entry)
        self.assertIn('destination', entry)
        self.assertIn('total_latency', entry)
        self.assertIn('path', entry)
        self.assertIn('created_at', entry)
