from rest_framework import serializers
from .models import *

class registerSerialzer(serializers.ModelSerializer):
    class Meta:
        model=users
        fields='__all__'

class rideSerializer(serializers.ModelSerializer):
    class Meta:
        model=ride
        fields='__all__'
        