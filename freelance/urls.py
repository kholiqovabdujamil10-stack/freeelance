from django.urls import path
from .views import *

urlpatterns = [
    path('register/', RegisterAPIView.as_view()),
    path('login/', LoginAPIView.as_view()),
    path('logout/', LogoutAPIView.as_view()),
    path('profile/', ProfileAPIView.as_view()),
    path('orders/', OrderListCreateAPIView.as_view()),
    path('orders/<int:pk>/', OrderDetailAPIView.as_view()),
    path('orders/<int:pk>/proposals/', ProposalListCreateAPIView.as_view()),
    path('proposals/<int:pk>/choose/', ChooseProposalAPIView.as_view()),
    path('orders/<int:pk>/submit/', SubmitOrderAPIView.as_view()),
    path('orders/<int:pk>/accept/', AcceptOrderAPIView.as_view())
    
]
