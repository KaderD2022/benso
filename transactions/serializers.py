from rest_framework import serializers
from .models import Transaction, Package

class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'
    
    
    def get_category(self, obj):
        # Conversion backend -> frontend
        mapping = {
            'internet': 'internet',
            'calls': 'appels',
            'combo': 'mixte'
        }
        return mapping.get(obj.package_type, obj.package_type)

    
    def get_type(self, obj):
        mapping = {
            'internet': 'Internet',
            'calls': 'Appels',
            'combo': 'Mixte'
        }
        return mapping.get(obj.package_type, obj.package_type.capitalize())

class TransactionSerializer(serializers.ModelSerializer):
    package = PackageSerializer(read_only=True)
    
    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ['user', 'status', 'created_at', 'updated_at']

