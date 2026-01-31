#!/bin/bash

echo "🏢 Testing CRM Module..."

# Test customer creation
echo "1. Creating new customer..."
curl -X POST http://localhost:8000/crm/customers \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{
    "name": "Acme Corporation",
    "email": "contact@acme.com",
    "phone": "+1234567890",
    "company": "Acme Corp",
    "industry": "Technology",
    "segment": "enterprise"
  }'

echo -e "\n2. Recording customer interaction..."
curl -X POST http://localhost:8000/crm/interactions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{
    "customer_id": 1,
    "interaction_type": "call",
    "subject": "Product Demo",
    "description": "Demonstrated AI features",
    "outcome": "positive"
  }'

echo -e "\n3. Recording sales transaction..."
curl -X POST http://localhost:8000/crm/transactions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{
    "customer_id": 1,
    "product_name": "Hypatix AI Premium",
    "amount": 5000.00,
    "quantity": 1,
    "transaction_date": "2024-01-30"
  }'

echo -e "\n4. Getting customer 360° view..."
curl -X GET http://localhost:8000/crm/customers/1/360 \
  -H "Authorization: Bearer test-token"

echo -e "\n5. Running churn risk analysis..."
curl -X GET http://localhost:8000/crm/churn-analysis \
  -H "Authorization: Bearer test-token"

echo -e "\n6. Getting sales forecast..."
curl -X GET http://localhost:8000/crm/sales-forecast \
  -H "Authorization: Bearer test-token"

echo -e "\n7. CRM Dashboard metrics..."
curl -X GET http://localhost:8000/crm/dashboard \
  -H "Authorization: Bearer test-token"

echo -e "\n8. List customers by segment..."
curl -X GET "http://localhost:8000/crm/customers?segment=enterprise" \
  -H "Authorization: Bearer test-token"

echo -e "\n✅ CRM Module testing complete!"
