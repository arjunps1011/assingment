from django.db import models

# Create your models here.
class users(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField()
    password=models.CharField(max_length=100)
    role=models.CharField(max_length=100,default='user')
    token=models.CharField(max_length=100,null=True,blank=True)

class ride(models.Model):
    driver=models.ForeignKey(users, on_delete=models.CASCADE, null=True, blank=True)
    rider=models.ForeignKey(users, on_delete=models.CASCADE, related_name='rider', null=True, blank=True)
    pickup_location=models.CharField(max_length=100)
    dropoff_location=models.CharField(max_length=100)
    current_location=models.CharField(max_length=100,null=True,blank=True)
    status=models.CharField(max_length=100, default='requested')
    Created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)