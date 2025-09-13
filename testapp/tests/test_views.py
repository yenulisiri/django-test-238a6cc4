from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculator')
        self.calculations_list_url = reverse('calculations_list')

    def test_post_endpoint_valid_addition(self):
        data = {'operation': 'add', 'num1': 5.0, 'num2': 3.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)
        self.assertTrue('calculation' in response.data)

    def test_post_endpoint_valid_subtraction(self):
        data = {'operation': 'subtract', 'num1': 5.0, 'num2': 3.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 2.0)
        self.assertTrue('calculation' in response.data)

    def test_post_endpoint_valid_multiplication(self):
        data = {'operation': 'multiply', 'num1': 5.0, 'num2': 3.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.0)
        self.assertTrue('calculation' in response.data)

    def test_post_endpoint_valid_division(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertTrue('calculation' in response.data)

    def test_post_endpoint_division_by_zero(self):
        data = {'operation': 'divide', 'num1': 10.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Division by zero')

    def test_post_endpoint_invalid_operation(self):
        data = {'operation': 'invalid', 'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid operation')

    def test_post_endpoint_missing_parameters(self):
        data = {'num1': 10.0, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Missing parameters')

    def test_post_endpoint_invalid_number_format(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 2.0}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['error'], 'Invalid number format')

    def test_get_endpoint_all_calculations(self):
        Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        Calculation.objects.create(num1=20.0, num2=10.0, operation='-', result=10.0)
        response = self.client.get(self.calculations_list_url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_get_endpoint_single_calculation(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        detail_url = reverse('calculations_detail', kwargs={'pk': calculation.pk})
        response = self.client.get(detail_url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 10.0)
        self.assertEqual(response.data['num2'], 5.0)
        self.assertEqual(response.data['operation'], '+')
        self.assertEqual(response.data['result'], 15.0)

    def test_get_endpoint_calculation_not_found(self):
        detail_url = reverse('calculations_detail', kwargs={'pk': 999})
        response = self.client.get(detail_url, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], 'Calculation not found')

    def test_delete_endpoint_calculation(self):
        calculation = Calculation.objects.create(num1=10.0, num2=5.0, operation='+', result=15.0)
        detail_url = reverse('calculations_detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(detail_url, format='json')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_delete_endpoint_calculation_not_found(self):
        detail_url = reverse('calculations_detail', kwargs={'pk': 999})
        response = self.client.delete(detail_url, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['error'], 'Calculation not found')

    def test_delete_endpoint_missing_pk(self):
         response = self.client.delete(self.calculations_list_url, format='json')
         self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
         self.assertEqual(response.data['error'], 'Must provide a Calculation ID to delete')