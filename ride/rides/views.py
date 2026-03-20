from django.shortcuts import render
from .serializers import *
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ViewSet
from django.contrib.auth.hashers import make_password, check_password
from rest_framework.decorators import action
import secrets

class UserViewSet(ViewSet):
    def create(self, request):
        data=request.data.copy()
        if not data.get('password'):
            return Response({'message':'password is required'}, status=status.HTTP_400_BAD_REQUEST)
        data['password']=make_password(data['password'])
        serializer=registerSerialzer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def login(self, request):
        email=request.data['email']
        password=request.data['password']
        user=users.objects.filter(email=email).first()
        if not user:
            return Response({'message':'user not found'}, status=status.HTTP_400_BAD_REQUEST)
        if check_password(password, user.password):
            user.token=secrets.token_hex(20)
            user.save()
            if user.role=='user':
                return Response({'message':'login successful','token':user.token,'user_type':'user'})
            else:
                return Response({'message':'login successful','token':user.token,'user_type':'driver'})
        else:
            return Response({'message':'invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

class RideViewSet(ViewSet):
    def create(self, request):
        token=request.headers.get('Authorization')
        pickup_location=request.data.get('pickup_location')
        dropoff_location=request.data.get('dropoff_location')
        if not pickup_location or not dropoff_location:
            return Response({'message':'pickup and dropoff location required'}, status=status.HTTP_400_BAD_REQUEST)
        if not token:
            return Response({'message':'token not found'}, status=status.HTTP_400_BAD_REQUEST)
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        data=ride.objects.create(rider=user, pickup_location=pickup_location, dropoff_location=dropoff_location)
        return Response({'message':'ride requested successfully'}, status=status.HTTP_201_CREATED)

    def list(self, request):
        token=request.headers.get('Authorization')
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        ride_requests=ride.objects.all()
        serializer=rideSerializer(ride_requests, many=True)
        return Response({'data':serializer.data}, status=status.HTTP_200_OK)

    def update(self, request, ride_id=None):
        token=request.headers.get('Authorization')
        if not token:
            return Response({'message':'token not found'}, status=status.HTTP_400_BAD_REQUEST)
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        ride_data=ride.objects.filter(id=ride_id).first()
        if not ride_data:
            return Response({'message':'ride not found'}, status=status.HTTP_400_BAD_REQUEST)
        if ride_data.driver == None:
            ride_data.driver=user
        else:
            if ride_data.driver != user:
                return Response({'message':'Ride already taken by another user'}, status=status.HTTP_400_BAD_REQUEST)
        new_status=request.data.get('status')
        if not new_status:
            return Response({'message':'status not found'}, status=status.HTTP_400_BAD_REQUEST)
        ride_data.status=new_status
        ride_data.save()
        return Response({'message':'status updated successfully'}, status=status.HTTP_200_OK)

    def retrieve(self, request, ride_id=None):
        token=request.headers.get('Authorization')
        if not token:
            return Response({'message':'token not found'}, status=status.HTTP_404_NOT_FOUND)
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_404_NOT_FOUND)
        data=ride.objects.filter(id=ride_id).first()
        if not data:
            return Response({'message':'ride not found'}, status=status.HTTP_400_BAD_REQUEST)
        serializer=rideSerializer(data)
        return Response({'data':serializer.data}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def get_user_rides(self, request):
        token=request.headers.get('Authorization')
        if not token:
            return Response({'message':'token not found'}, status=status.HTTP_401_UNAUTHORIZED)
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        if user.role == 'driver':
            rides = ride.objects.filter(driver=user)
        else:
            rides = ride.objects.filter(rider=user)
        serialzer=rideSerializer(rides,many=True)
        return Response({'data':serialzer.data}, status=status.HTTP_200_OK)

    @action(detail=True, methods=['put'])
    def update_location(self, request, pk=None):
        token=request.headers.get('Authorization')
        if not token:
            return Response({'message':'token not found'}, status=status.HTTP_401_UNAUTHORIZED)
        user=users.objects.filter(token=token).first()
        if not user:
            return Response({'message':'invalid token'}, status=status.HTTP_404_NOT_FOUND)
        rides=ride.objects.filter(id=pk, status='Accepted', driver=user).first()
        if not rides:
            return Response({'message':'ride not found'}, status=status.HTTP_404_NOT_FOUND)
        location=request.data.get('current_location')
        if not location:
            return Response({'message':'location not found'}, status=status.HTTP_404_NOT_FOUND)
        rides.current_location=location
        rides.save()
        return Response({'message':'location updated successfully'}, status=status.HTTP_200_OK)
