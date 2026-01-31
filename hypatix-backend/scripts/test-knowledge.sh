#!/bin/bash

echo "📚 Testing Knowledge Base (RAG) System..."

# Test file uploads
echo "1. Testing PDF upload..."
curl -X POST http://localhost:8000/knowledge/upload \
  -H "Authorization: Bearer test-token" \
  -F "file=@test-document.pdf"

echo -e "\n2. Testing Excel upload..."
curl -X POST http://localhost:8000/knowledge/upload \
  -H "Authorization: Bearer test-token" \
  -F "file=@test-spreadsheet.xlsx"

echo -e "\n3. List uploaded documents..."
curl -X GET http://localhost:8000/knowledge/documents \
  -H "Authorization: Bearer test-token"

echo -e "\n4. Search knowledge base..."
curl -X POST http://localhost:8000/knowledge/search \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{"query": "machine learning", "limit": 5}'

echo -e "\n5. Get document text..."
curl -X GET http://localhost:8000/knowledge/documents/1/text \
  -H "Authorization: Bearer test-token"

echo -e "\n6. AI prediction with knowledge context..."
curl -X POST http://localhost:8000/ai/predict-with-context \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d '{
    "model_name": "sentiment",
    "input_data": {"text": "This product is amazing!"},
    "context_query": "product reviews"
  }'

echo -e "\n7. Knowledge base statistics..."
curl -X GET http://localhost:8000/knowledge/stats \
  -H "Authorization: Bearer test-token"

echo -e "\n✅ Knowledge Base RAG testing complete!"
