import pytest
import os
import django
from django.test import Client

# Ensure Django settings are configured
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()


@pytest.mark.django_db
def test_generate_pdf_view():
    """Test that the PDF generation endpoint returns a valid PDF."""
    client = Client()
    response = client.get('/generate/', {'level': 'medium', 'seed': '42'})
    
    assert response.status_code == 200
    assert response['Content-Type'] == 'application/pdf'
    assert 'killer_sudoku_medium_42.pdf' in response['Content-Disposition']


@pytest.mark.django_db
def test_generate_pdf_invalid_level():
    """Test that invalid level defaults to medium."""
    client = Client()
    response = client.get('/generate/', {'level': 'invalid', 'seed': '42'})
    
    assert response.status_code == 200
    assert response['Content-Type'] == 'application/pdf'


@pytest.mark.django_db
def test_generate_pdf_invalid_seed():
    """Test that invalid seed defaults to 42."""
    client = Client()
    response = client.get('/generate/', {'level': 'medium', 'seed': 'invalid'})
    
    assert response.status_code == 200
    assert response['Content-Type'] == 'application/pdf'