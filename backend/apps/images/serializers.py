"""
Images app serializers.
"""
from rest_framework import serializers
from .models import ImageProvider, GeneratedImage


class ImageProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageProvider
        fields = '__all__'
        extra_kwargs = {'api_key': {'write_only': True}}


class GeneratedImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = GeneratedImage
        fields = '__all__'
