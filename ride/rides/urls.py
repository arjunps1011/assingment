from django.urls import path
from .views import *
urlpatterns = [
    path('register/',UserViewSet.as_view({'post':'create'})),
    path('login/',UserViewSet.as_view({'post':'login'})),
    path('ride/',RideViewSet.as_view({'post':'create','get':'list'})),
    path('ride/<int:ride_id>/', RideViewSet.as_view({'put':'update', 'get':'retrieve'})),
    path('my_rides/', RideViewSet.as_view({'get':'get_user_rides'})),
    path('ride/<int:pk>/current_location/', RideViewSet.as_view({'put':'update_location'})),
]