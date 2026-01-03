from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.workspace.models import Workspace, WorkspaceCategory

from django.contrib.auth import get_user_model

User = get_user_model()

class WorkspaceAPITestCase(APITestCase):
    def setUp(self):
        # Test için bir kullanıcı oluştur
        self.user = User.objects.create_user(
            username='testuser', 
            password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        # Kategori oluştur
        self.category = WorkspaceCategory.objects.create(
            title="Test Category"
        )
        
        # Workspace oluştur
        self.workspace = Workspace.objects.create(
            title="Test Workspace",
            description="Test description",
            category=self.category,
            creator=self.user,
        )
        
        # API URL'leri
        self.workspace_list_url = reverse('workspace-list')
        self.workspace_detail_url = reverse('workspace-detail', args=[self.workspace.id])
    
    def test_workspace_list(self):
        # Workspace listesi al
        response = self.client.get(self.workspace_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_workspace_create(self):
        # Yeni workspace oluştur
        data = {
            'title': 'New Workspace',
            'description': 'New description',
            'category': self.category.id,
            'creator': self.user.id,
            'status': 'Şəxsi',
        }
        response = self.client.post(self.workspace_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Workspace.objects.count(), 2)
    
    def test_workspace_detail(self):
        # Workspace detayını al
        response = self.client.get(self.workspace_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.workspace.title)

    def test_workspace_update(self):
        # Workspace güncelle
        data = {
            'title': 'Updated Workspace',
            'description': 'Updated description',
            'category': self.category.id,
        }
        response = self.client.put(self.workspace_detail_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.workspace.refresh_from_db()
        self.assertEqual(self.workspace.title, 'Updated Workspace')

    def test_workspace_delete(self):
        # Workspace sil
        response = self.client.delete(self.workspace_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Workspace.objects.count(), 0)
