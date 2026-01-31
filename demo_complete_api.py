import asyncio
import requests
from datetime import datetime, timedelta

# Base URL for API
BASE_URL = "http://localhost:8000"

async def demo_complete_talkbot_api():
    """Complete demo of TalkBot API features"""
    
    print("🤖 TalkBot Complete API Demo")
    print("=" * 50)
    
    # 1. Register and Login
    print("\n👤 1. Authentication Demo")
    
    # Register user
    user_data = {
        "username": "demo_user",
        "email": "demo@talkbot.com",
        "password": "demo123",
        "full_name": "Demo User",
        "role": "user"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        if response.status_code == 200:
            print("✅ User registered successfully")
        else:
            print(f"ℹ️  Registration response: {response.status_code}")
    except Exception as e:
        print(f"❌ Registration error: {e}")
    
    # Login
    login_data = {"username": "demo_user", "password": "demo123"}
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ Login successful")
        else:
            print(f"❌ Login failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # 2. Bot Management
    print("\n🤖 2. Bot Management Demo")
    
    # Create bot
    bot_data = {
        "name": "Customer Service Bot",
        "description": "Automated customer service assistant",
        "bot_type": "customer_service"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/bots/", json=bot_data, headers=headers)
        if response.status_code == 200:
            bot_info = response.json()
            bot_id = bot_info["id"]
            print(f"✅ Bot created: {bot_info['name']} (ID: {bot_id})")
        else:
            print(f"❌ Bot creation failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Bot creation error: {e}")
        return
    
    # Activate bot
    try:
        response = requests.post(f"{BASE_URL}/bots/{bot_id}/activate", headers=headers)
        if response.status_code == 200:
            print("✅ Bot activated")
    except Exception as e:
        print(f"❌ Bot activation error: {e}")
    
    # 3. Conversation Management
    print("\n💬 3. Conversation Demo")
    
    # Start conversation
    conv_data = {
        "bot_id": bot_id,
        "customer_phone": "+628123456789",
        "customer_name": "John Doe"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/conversations/", json=conv_data, headers=headers)
        if response.status_code == 200:
            conv_info = response.json()
            conv_id = conv_info["id"]
            print(f"✅ Conversation started (ID: {conv_id})")
        else:
            print(f"❌ Conversation creation failed: {response.text}")
            return
    except Exception as e:
        print(f"❌ Conversation error: {e}")
        return
    
    # Add messages
    messages = [
        {"conversation_id": conv_id, "sender_type": "customer", "content": "Hello, I need help"},
        {"conversation_id": conv_id, "sender_type": "bot", "content": "Hi! How can I assist you today?"},
        {"conversation_id": conv_id, "sender_type": "customer", "content": "I want to check my account balance"},
        {"conversation_id": conv_id, "sender_type": "bot", "content": "I can help you with that. Let me check your account."}
    ]
    
    for msg_data in messages:
        try:
            response = requests.post(f"{BASE_URL}/conversations/messages", json=msg_data, headers=headers)
            if response.status_code == 200:
                print(f"✅ Message added: {msg_data['sender_type']} - {msg_data['content'][:30]}...")
        except Exception as e:
            print(f"❌ Message error: {e}")
    
    # End conversation
    try:
        response = requests.put(f"{BASE_URL}/conversations/{conv_id}/end", headers=headers)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Conversation ended (Duration: {result.get('duration_seconds', 0)}s)")
    except Exception as e:
        print(f"❌ End conversation error: {e}")
    
    # 4. Voice Call Scheduling
    print("\n📞 4. Voice Call Scheduling Demo")
    
    # Schedule calls
    call_data = {
        "phone_number": "+628987654321",
        "customer_name": "Jane Smith",
        "scheduled_time": (datetime.now() + timedelta(minutes=1)).isoformat(),
        "call_type": "reminder"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/voice-call/schedule", json=call_data, headers=headers)
        if response.status_code == 200:
            call_info = response.json()
            print(f"✅ Call scheduled: {call_info['phone_number']} at {call_info['scheduled_time']}")
    except Exception as e:
        print(f"❌ Call scheduling error: {e}")
    
    # 5. Analytics
    print("\n📊 5. Analytics Demo")
    
    try:
        response = requests.get(f"{BASE_URL}/analytics/overview", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Overview Stats:")
            print(f"   📈 Total Conversations: {stats['total_conversations']}")
            print(f"   ⏱️  Average Duration: {stats['average_duration']:.1f}s")
            print(f"   ✅ Completed: {stats['completed_conversations']}")
    except Exception as e:
        print(f"❌ Analytics error: {e}")
    
    # Bot performance
    try:
        response = requests.get(f"{BASE_URL}/analytics/bot-performance", headers=headers)
        if response.status_code == 200:
            performance = response.json()
            for bot_perf in performance:
                print(f"✅ Bot Performance: {bot_perf['bot_name']}")
                print(f"   📞 Total Calls: {bot_perf['total_calls']}")
                print(f"   📈 Success Rate: {bot_perf['success_rate']:.1f}%")
    except Exception as e:
        print(f"❌ Bot performance error: {e}")
    
    # 6. Settings Management
    print("\n⚙️ 6. Settings Demo")
    
    try:
        response = requests.get(f"{BASE_URL}/settings/all", headers=headers)
        if response.status_code == 200:
            settings = response.json()
            print("✅ Current Settings:")
            print(f"   🔊 Voice Provider: {settings['voice']['provider']}")
            print(f"   🌐 Default Language: {settings['voice']['language']}")
            print(f"   📧 Email Notifications: {settings['notification']['email_notifications']}")
    except Exception as e:
        print(f"❌ Settings error: {e}")
    
    # Test voice settings
    try:
        response = requests.post(f"{BASE_URL}/settings/test-voice", headers=headers)
        if response.status_code == 200:
            test_result = response.json()
            print(f"✅ Voice Test: {test_result['message']}")
    except Exception as e:
        print(f"❌ Voice test error: {e}")
    
    print("\n🏁 Complete API Demo Finished!")
    print("\n📖 Available Endpoints:")
    print("   🔐 /auth/* - Authentication & user management")
    print("   🤖 /bots/* - Bot CRUD operations")
    print("   💬 /conversations/* - Chat & messaging")
    print("   📞 /voice-call/* - Call scheduling")
    print("   📊 /analytics/* - Statistics & reports")
    print("   ⚙️ /settings/* - Configuration management")
    print("   📡 /live-monitoring/* - Real-time monitoring")
    print("\n🌐 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    asyncio.run(demo_complete_talkbot_api())
