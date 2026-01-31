import asyncio
import requests
from datetime import datetime, timedelta

# Base URL for API
BASE_URL = "http://localhost:8000"

async def demo_voice_call_scheduling():
    """Demo script untuk menguji voice call scheduling"""
    
    print("🎯 TalkBot Voice Call Agent Demo")
    print("=" * 40)
    
    # 1. Schedule beberapa panggilan
    calls_to_schedule = [
        {
            "phone_number": "+628123456789",
            "customer_name": "John Doe", 
            "scheduled_time": (datetime.now() + timedelta(minutes=1)).isoformat(),
            "call_type": "reminder",
            "max_retries": 2
        },
        {
            "phone_number": "+628987654321",
            "customer_name": "Jane Smith",
            "scheduled_time": (datetime.now() + timedelta(minutes=2)).isoformat(), 
            "call_type": "survey",
            "max_retries": 3
        },
        {
            "phone_number": "+628555666777",
            "customer_name": "Bob Wilson",
            "scheduled_time": (datetime.now() + timedelta(seconds=30)).isoformat(),
            "call_type": "follow_up",
            "max_retries": 1
        }
    ]
    
    scheduled_ids = []
    
    print("\n📅 Scheduling calls...")
    for call_data in calls_to_schedule:
        try:
            response = requests.post(f"{BASE_URL}/voice-call/schedule", json=call_data)
            if response.status_code == 200:
                call_info = response.json()
                scheduled_ids.append(call_info["id"])
                print(f"✅ Scheduled call {call_info['id']} to {call_data['phone_number']}")
            else:
                print(f"❌ Failed to schedule call: {response.text}")
        except Exception as e:
            print(f"❌ Error scheduling call: {e}")
    
    # 2. Lihat daftar panggilan terjadwal
    print(f"\n📋 Viewing scheduled calls...")
    try:
        response = requests.get(f"{BASE_URL}/voice-call/schedules")
        if response.status_code == 200:
            schedules = response.json()
            for schedule in schedules:
                print(f"📞 ID: {schedule['id']}, Phone: {schedule['phone_number']}, "
                      f"Status: {schedule['status']}, Time: {schedule['scheduled_time']}")
    except Exception as e:
        print(f"❌ Error getting schedules: {e}")
    
    # 3. Execute satu panggilan secara manual
    if scheduled_ids:
        print(f"\n🔥 Executing call {scheduled_ids[0]} manually...")
        try:
            response = requests.post(f"{BASE_URL}/voice-call/schedules/{scheduled_ids[0]}/execute")
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Call executed: {result['message']}")
                print(f"📊 Result: {result['result']}")
            else:
                print(f"❌ Failed to execute call: {response.text}")
        except Exception as e:
            print(f"❌ Error executing call: {e}")
    
    # 4. Monitor panggilan yang pending
    print(f"\n⏰ Checking pending calls...")
    for i in range(5):  # Check for 5 minutes
        try:
            response = requests.get(f"{BASE_URL}/voice-call/pending-calls")
            if response.status_code == 200:
                pending = response.json()
                print(f"⏱️  Minute {i+1}: {pending['count']} pending calls")
                if pending['count'] > 0:
                    for call in pending['calls']:
                        print(f"   📞 {call['phone_number']} - {call['customer_name']}")
            
            await asyncio.sleep(60)  # Wait 1 minute
            
        except Exception as e:
            print(f"❌ Error checking pending calls: {e}")
    
    print("\n🏁 Demo completed!")

if __name__ == "__main__":
    asyncio.run(demo_voice_call_scheduling())
