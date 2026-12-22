from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import *
from .serializers import *
from django.shortcuts import get_object_or_404

# Create your views here.


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        if not username or not password:
            return Response({'error': 'Please enter your username and password'}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username=username).exists():
            return Response({'error': 'This username is already taken'}, status=status.HTTP_400_BAD_REQUEST)
        User.objects.create_user(username=username, password=password)
        return Response({'message': 'Account created successfully'}, status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return Response({'message': 'You are logged in successfully'}, status=status.HTTP_200_OK)
        return Response({'error': 'Wrong username or password'}, status=status.HTTP_400_BAD_REQUEST)


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        logout(request)
        return Response({'message': 'You have been logged out'}, status=status.HTTP_200_OK)
    
    
    






class ProfileAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        profile = Profile.objects.get(user=request.user)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)



class OrderListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        orders = Order.objects.all()
        title = request.query_params.get('title')
        order_status = request.query_params.get('status')
        min_budget = request.query_params.get('min_budget')
        if title:
            orders = orders.filter(title__icontains=title)
        if order_status:
            orders = orders.filter(status=order_status)
        if min_budget:
            orders = orders.filter(budget__gte=min_budget)
        return Response(OrderSerializer(orders, many=True).data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(customer=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    
    
    
    
class OrderDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        order = Order.objects.get(id=pk)
        return Response(OrderSerializer(order).data, status=status.HTTP_200_OK)


    def put(self, request, pk):
        order = Order.objects.get(id=pk)
        serializer = OrderSerializer(order, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def patch(self, request, pk):
        order = Order.objects.get(id=pk)
        serializer = OrderSerializer(order, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def delete(self, request, pk):
        order = Order.objects.get(id=pk)
        order.delete()
        return Response({'message': 'Order deleted successfully'}, status=status.HTTP_200_OK)



class ProposalListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        proposals = Proposal.objects.filter(order=order)
        return Response(ProposalSerializer(proposals, many=True).data, status=status.HTTP_200_OK)


    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        if order.customer == request.user:
            return Response({'error': 'You cannot send a proposal for your own order'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = ProposalSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(order=order, executor=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ChooseProposalAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        proposal = get_object_or_404(Proposal, id=pk)
        order = proposal.order
        if order.customer != request.user:
            return Response({'error': 'Only the customer can choose a proposal'}, status=status.HTTP_403_FORBIDDEN)
        
        if order.status != 'open':
            return Response({'error': 'This order is not open'}, status=status.HTTP_400_BAD_REQUEST)
        customer = Profile.objects.get(user=request.user)
        if customer.balance < proposal.price:
            return Response({'error': 'Your balance is too low for this proposal'}, status=status.HTTP_400_BAD_REQUEST)
        
        customer.balance -= proposal.price
        customer.frozen += proposal.price
        customer.save()
        
        order.executor = proposal.executor
        order.price = proposal.price
        order.status = 'in_progress'
        order.save()
        
        proposal.status = 'accepted'
        proposal.save()
        return Response({'message': 'Executor selected successfully'}, status=status.HTTP_200_OK)


class SubmitOrderAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        if order.executor != request.user:
            return Response({'error': 'Only the assigned executor can submit this order'}, status=status.HTTP_403_FORBIDDEN)
        if order.status != 'in_progress':
            return Response({'error': 'This order is not in progress'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = 'review'
        order.save()
        return Response({'message': 'Order sent for customer review'}, status=status.HTTP_200_OK)


class AcceptOrderAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        order = get_object_or_404(Order, id=pk)
        if order.customer != request.user:
            return Response({'error': 'Only the customer can accept this order'}, status=status.HTTP_403_FORBIDDEN)
        
        if order.status != 'review':
            return Response({'error': 'This order is not ready for acceptance yet'}, status=status.HTTP_400_BAD_REQUEST)
        customer = Profile.objects.get(user=request.user)
        executor = Profile.objects.get(user=order.executor)
        customer.frozen -= order.price
        executor.balance += order.price
        customer.save()
        executor.save()
        
        order.status = 'done'
        order.save()
        
        return Response({'message': 'Order completed and payment transferred successfully'}, status=status.HTTP_200_OK)