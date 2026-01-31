#!/bin/bash

echo "🔍 Running Audit Trail Demo..."

# Test endpoints to generate audit logs
echo "1. Testing authentication..."
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "test123"}'

echo -e "\n2. Testing AI prediction..."
curl -X POST http://localhost:8000/ai/predict \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{"model_name": "sentiment", "input_data": {"text": "This is great!"}}'

echo -e "\n3. Testing analytics..."
curl -X GET http://localhost:8000/analytics/dashboard \
  -H "Authorization: Bearer test-token"

echo -e "\n4. Viewing audit logs (admin only)..."
curl -X GET "http://localhost:8000/audit/logs?limit=10" \
  -H "Authorization: Bearer admin-token"

echo -e "\n5. Audit statistics..."
curl -X GET http://localhost:8000/audit/stats \
  -H "Authorization: Bearer admin-token"

echo -e "\n✅ Audit trail demo complete!"
echo "Check the audit_logs table in PostgreSQL for immutable records."
