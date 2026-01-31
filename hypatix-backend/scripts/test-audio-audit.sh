#!/bin/bash

echo "🎵 Testing Audio Audit Module..."

# Create sample base64 audio (simulated)
SAMPLE_AUDIO_B64="UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmGgU7k9n1unEiBC13yO/eizEIHWq+8+OWT"

echo "1. Uploading audio for audit..."
curl -X POST http://localhost:8000/audio-audit/upload \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token" \
  -d "{
    \"filename\": \"customer_call_001.wav\",
    \"audio_base64\": \"$SAMPLE_AUDIO_B64\",
    \"metadata\": {\"customer_id\": \"CUST001\", \"call_type\": \"support\"}
  }"

echo -e "\n2. Checking audit status..."
sleep 2
curl -X GET http://localhost:8000/audio-audit/status/[AUDIT_ID] \
  -H "Authorization: Bearer test-token"

echo -e "\n3. Listing all audits..."
curl -X GET http://localhost:8000/audio-audit/audits \
  -H "Authorization: Bearer test-token"

echo -e "\n4. Getting compliance dashboard..."
curl -X GET http://localhost:8000/audio-audit/compliance-dashboard \
  -H "Authorization: Bearer test-token"

echo -e "\n5. Getting audit results (after completion)..."
sleep 5
curl -X GET http://localhost:8000/audio-audit/result/[AUDIT_ID] \
  -H "Authorization: Bearer test-token"

echo -e "\n✅ Audio Audit Module testing complete!"
echo "Note: Replace [AUDIT_ID] with actual audit ID from upload response"
