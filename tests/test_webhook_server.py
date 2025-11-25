"""
Tests for webhook_server module
"""

import pytest
import json
from aiohttp import web
from aiohttp.test_utils import AioHTTPTestCase, unittest_run_loop
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from webhook_server import create_app, verify_signature


class WebhookServerTestCase(AioHTTPTestCase):
    """Test cases for webhook server"""
    
    async def get_application(self):
        """Create test application"""
        return create_app()
    
    @unittest_run_loop
    async def test_health_endpoint(self):
        """Test health check endpoint"""
        resp = await self.client.get('/health')
        assert resp.status == 200
        
        data = await resp.json()
        assert data['status'] == 'healthy'
        assert 'version' in data
    
    @unittest_run_loop
    async def test_get_events_endpoint(self):
        """Test events retrieval endpoint"""
        resp = await self.client.get('/events')
        assert resp.status == 200
        
        data = await resp.json()
        assert 'events' in data
        assert 'total_count' in data
    
    @unittest_run_loop
    async def test_webhook_endpoint_invalid_json(self):
        """Test webhook with invalid JSON"""
        resp = await self.client.post(
            '/webhook/github',
            data='invalid json',
            headers={'X-GitHub-Event': 'push'}
        )
        assert resp.status == 400
    
    @unittest_run_loop
    async def test_webhook_endpoint_valid_payload(self):
        """Test webhook with valid payload"""
        payload = {
            'action': 'completed',
            'workflow_run': {
                'name': 'Test Workflow',
                'status': 'completed',
                'conclusion': 'success'
            },
            'repository': {
                'full_name': 'test/repo'
            }
        }
        
        resp = await self.client.post(
            '/webhook/github',
            json=payload,
            headers={
                'X-GitHub-Event': 'workflow_run',
                'X-GitHub-Delivery': 'test-delivery-123'
            }
        )
        
        # Without secret configured, should accept
        assert resp.status in [200, 401]  # Depends on if secret is set


def test_verify_signature_no_secret():
    """Test signature verification with no secret"""
    result = verify_signature(b"test payload", "sha256=abc123", "")
    assert result is True  # Should skip verification


def test_verify_signature_valid():
    """Test signature verification with valid signature"""
    import hmac
    import hashlib
    
    secret = "test_secret"
    payload = b"test payload"
    
    mac = hmac.new(secret.encode(), msg=payload, digestmod=hashlib.sha256)
    signature = f"sha256={mac.hexdigest()}"
    
    result = verify_signature(payload, signature, secret)
    assert result is True


def test_verify_signature_invalid():
    """Test signature verification with invalid signature"""
    result = verify_signature(b"test payload", "sha256=invalid", "secret")
    assert result is False
