from django.shortcuts import render
from rest_framework import generics, viewsets
from .serialization import *
from .models import *
from rest_framework.response import Response
from rest_framework.exceptions import NotFound, status
from rest_framework import permissions
from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import api_view
# Create your views here.

class VehicleCategoryView(viewsets.ViewSet):
    def list(self, request):
        queryset = VehicleCategory.objects.all()
        serializer = VehicleCategorySerialization(queryset, many =True)
        return Response(serializer.data)
    
class VehicleCategoryCreateView(generics.CreateAPIView):
    queryset = VehicleCategory.objects.all()
    serializer_class = VehicleCategorySerialization

class VehicleCategoryGetbyidView(generics.RetrieveAPIView):
    queryset = VehicleCategory.objects.all()
    serializer_class = VehicleCategoryListSerialization
    lookup_field ='id'

class VehicleView(generics.ListAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization
    pagination_class = PageNumberPagination 
    permission_classes = [permissions.AllowAny]

class VehicleAddView(generics.CreateAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization
    permission_classes = [permissions.IsAuthenticated]

class VehicleGetbyidView(generics.RetrieveAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization
    def get_object(self):
        try:
            return super().get_object()
        except Vehicle.DoesNotExist:
            raise NotFound(detail="Vehicle not found", code=404)


class VehicleUpdateView(generics.UpdateAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization

class VehicleDeleteView(generics.DestroyAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization
    permission_classes = [permissions.IsAuthenticated]

class SearchView(generics.ListAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerialization
    pagination_class = PageNumberPagination
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        try:
            queryset = super().get_queryset()
            search_query = self.request.query_params.get('title', None)

            if search_query:
                queryset = queryset.filter(title__icontains=search_query)

            return queryset
        except Exception as e:
            return Response({"error": "No Product Found"}, status=400)

class VehicleOrdersGetView(generics.RetrieveUpdateDestroyAPIView):
    queryset = VehicleOrders.objects.all()
    serializer_class = VehicleOrdersSerializer

from users.utils import create_user
from rest_framework.exceptions import ValidationError


class VehicleOrdersCreateView(generics.ListCreateAPIView):
    queryset = VehicleOrders.objects.all()
    serializer_class = VehicleOrdersSerializer

    def perform_create(self, serializer):
        # Get the data from the request
        username = self.request.data.get('username')
        email = self.request.data.get('email')
        password = self.request.data.get('password', 'default_password')  #password halena ki default ma jancha

        # error dekhaune if field is not filled
        if not username:
            raise ValidationError("Username is required.")
        if not email:
            raise ValidationError("Email is required.")
        
        # Create the user with the given username, email, and password
        user = create_user(username=username, email=email, password=password)

        # vehicle ko existence patta lagaune
        vehicle_id = self.request.data.get('vehicle')
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
        except Vehicle.DoesNotExist:
            raise ValidationError("Vehicle not found.")

        
        serializer.save(vehicle=vehicle, user=user)

@api_view(['POST'])
def book_now(request):
    if request.method == 'POST':
        # incoming request data
        print("Request data:", request.data)
        
        serializer = VehicleRentalSerializer(data=request.data)
        if serializer.is_valid():
            try:
                # Vehicle ko availability check garcha yesle
                vehicle_title = serializer.validated_data['vehicle']
                print("Searching for vehicle:", vehicle_title)
                vehicle = Vehicle.objects.get(title=vehicle_title)
                
                rental_date = serializer.validated_data['rental_date']
                quantity = serializer.validated_data['quantity']
                
                
                print("Vehicle found:", vehicle.title)
                
                # Create rental entry
                rental = VehicleRental.objects.create(
                    vehicle=vehicle,
                    user_name=serializer.validated_data['user_name'],
                    user_email=serializer.validated_data['user_email'],
                    rental_date=rental_date,
                    quantity=quantity
                )
                # for rental creation
                print("Rental created:", rental)
                
                return Response({'message': 'Booking successful!'}, status=status.HTTP_200_OK)
            except Vehicle.DoesNotExist:
                print("Vehicle not found:", vehicle_title)
                return Response({'error': 'Pick any vehicle: FZ FI V3 Standard, Yamaha R15 V4, Yamaha FZ-X, Vespa, Ray Zr 125, Honda Grazia, Suzuki Celerio, Hyundai Elantra, Deepal S07, BYD Atto 3, Land Cruiser 200, Mercedes S Class, Range Rover, Tesla Model S, Toyota Hilux, Ford Ranger, Mitsubishi L200'}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                # for unexpected errors
                print("Unexpected error:", e)
                return Response({'error': 'An unexpected error occurred.', 'details': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            print("Invalid data:", serializer.errors)
            return Response({'error': 'Please ensure the quantity is one.', 'details': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        
from django.http import JsonResponse
from .models import Vehicle

def get_vehicles(request):
    if request.method == "GET":
        vehicles = Vehicle.objects.all().values("id", "title")
        return JsonResponse(list(vehicles), safe=False)