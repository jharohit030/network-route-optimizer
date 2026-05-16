from rest_framework import serializers
from .models import Node, Edge, RouteHistory


class NodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Node
        fields = ['id', 'name']


class EdgeSerializer(serializers.ModelSerializer):
    source = serializers.SlugRelatedField(slug_field='name', queryset=Node.objects.all())
    destination = serializers.SlugRelatedField(slug_field='name', queryset=Node.objects.all())

    class Meta:
        model = Edge
        fields = ['id', 'source', 'destination', 'latency']

    def validate(self, data):
        if data['source'] == data['destination']:
            raise serializers.ValidationError("Source and destination cannot be the same.")
        if data['latency'] <= 0:
            raise serializers.ValidationError("Latency must be greater than 0.")
        if Edge.objects.filter(source=data['source'], destination=data['destination']).exists():
            raise serializers.ValidationError("Edge already exists between these nodes.")
        return data


class ShortestRouteRequestSerializer(serializers.Serializer):
    source = serializers.CharField()
    destination = serializers.CharField()


class RouteHistorySerializer(serializers.ModelSerializer):
    source = serializers.SlugRelatedField(slug_field='name', read_only=True)
    destination = serializers.SlugRelatedField(slug_field='name', read_only=True)

    class Meta:
        model = RouteHistory
        fields = ['id', 'source', 'destination', 'total_latency', 'path', 'created_at']
