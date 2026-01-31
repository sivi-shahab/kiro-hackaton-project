import asyncio
import requests
import base64
import json

# Base URL for API
BASE_URL = "http://localhost:8000"

def create_sample_audio_base64():
    """Create sample audio data in Base64 format"""
    # Simulate audio file content (in real scenario, this would be actual audio data)
    sample_audio_data = b"RIFF\x24\x08\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x08\x00\x00" + b"\x00" * 2000
    return base64.b64encode(sample_audio_data).decode('utf-8')

async def demo_audio_processing():
    """Demo audio processing pipeline"""
    
    print("🎵 TalkBot Audio Processing Pipeline Demo")
    print("=" * 50)
    
    # 1. Login first
    print("\n🔐 1. Authentication")
    login_data = {"username": "demo_user", "password": "demo123"}
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            token = token_data["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print("✅ Login successful")
        else:
            print("❌ Login failed - using demo without auth")
            headers = {}
    except Exception as e:
        print(f"❌ Login error: {e}")
        headers = {}
    
    # 2. Get pipeline information
    print("\n📋 2. Pipeline Information")
    try:
        response = requests.get(f"{BASE_URL}/audio-processing/pipeline-status", headers=headers)
        if response.status_code == 200:
            pipeline_info = response.json()
            print("✅ Pipeline Stages:")
            for stage in pipeline_info["stages"]:
                print(f"   📍 {stage['name']}: {stage['description']}")
            print(f"✅ Supported formats: {', '.join(pipeline_info['supported_formats'])}")
            print(f"✅ Max file size: {pipeline_info['max_file_size']}")
    except Exception as e:
        print(f"❌ Pipeline info error: {e}")
    
    # 3. Upload audio files
    print("\n📤 3. Audio Upload & Processing")
    
    # Sample audio files to upload
    audio_files = [
        {
            "filename": "customer_call_001.wav",
            "audio_base64": create_sample_audio_base64(),
            "metadata": {"customer_id": "CUST001", "call_type": "complaint"}
        },
        {
            "filename": "compliance_check_002.wav", 
            "audio_base64": create_sample_audio_base64(),
            "metadata": {"customer_id": "CUST002", "call_type": "loan_application"}
        }
    ]
    
    job_ids = []
    
    for audio_file in audio_files:
        try:
            response = requests.post(f"{BASE_URL}/audio-processing/upload", json=audio_file, headers=headers)
            if response.status_code == 200:
                job_info = response.json()
                job_ids.append(job_info["id"])
                print(f"✅ Audio uploaded: {job_info['filename']} (Job ID: {job_info['id']})")
                print(f"   📊 Status: {job_info['status']}")
                print(f"   🔄 Stage: {job_info['pipeline_stage']}")
            else:
                print(f"❌ Upload failed: {response.text}")
        except Exception as e:
            print(f"❌ Upload error: {e}")
    
    # 4. Monitor processing jobs
    print("\n🔍 4. Processing Monitoring")
    
    for i in range(10):  # Monitor for up to 10 iterations
        print(f"\n⏱️  Check #{i+1}")
        
        try:
            # Get all jobs
            response = requests.get(f"{BASE_URL}/audio-processing/jobs", headers=headers)
            if response.status_code == 200:
                jobs = response.json()
                
                for job in jobs[:3]:  # Show first 3 jobs
                    print(f"📋 Job {job['id']}: {job['filename']}")
                    print(f"   📊 Status: {job['status']}")
                    print(f"   🔄 Stage: {job['pipeline_stage']}")
                    
                    if job['status'] == 'completed':
                        print(f"   ✅ Completed in {job['processing_time']:.1f}s")
                        if job['transcription_text']:
                            print(f"   📝 Transcription: {job['transcription_text'][:50]}...")
                        if job['compliance_score']:
                            print(f"   🛡️  Compliance Score: {job['compliance_score']:.1f}/100")
                        if job['redacted_text']:
                            print(f"   🔒 Redacted: {job['redacted_text'][:50]}...")
                    elif job['status'] == 'failed':
                        print(f"   ❌ Failed: {job.get('error_message', 'Unknown error')}")
                    
                    print()
                
                # Check if any jobs are still processing
                processing_jobs = [j for j in jobs if j['status'] in ['uploaded', 'processing']]
                if not processing_jobs:
                    print("✅ All jobs completed!")
                    break
            
        except Exception as e:
            print(f"❌ Monitoring error: {e}")
        
        await asyncio.sleep(3)  # Wait 3 seconds between checks
    
    # 5. Get detailed job results
    print("\n📊 5. Detailed Results")
    
    for job_id in job_ids[:2]:  # Show details for first 2 jobs
        try:
            response = requests.get(f"{BASE_URL}/audio-processing/jobs/{job_id}", headers=headers)
            if response.status_code == 200:
                job = response.json()
                print(f"\n🔍 Detailed Results for Job {job_id}:")
                print(f"   📁 File: {job['filename']}")
                print(f"   📊 Status: {job['status']}")
                
                if job['transcription_text']:
                    print(f"   📝 Original Text: {job['transcription_text']}")
                
                if job['compliance_score'] is not None:
                    print(f"   🛡️  Compliance Score: {job['compliance_score']}/100")
                    if job['compliance_issues']:
                        issues = job['compliance_issues'].get('issues', [])
                        if issues:
                            print(f"   ⚠️  Issues Found: {len(issues)}")
                            for issue in issues[:3]:  # Show first 3 issues
                                print(f"      - {issue}")
                
                if job['pii_detected']:
                    pii_found = job['pii_detected'].get('pii_found', {})
                    if pii_found:
                        print(f"   🔍 PII Detected: {list(pii_found.keys())}")
                
                if job['redacted_text']:
                    print(f"   🔒 Redacted Text: {job['redacted_text']}")
                
                if job['processing_time']:
                    print(f"   ⏱️  Processing Time: {job['processing_time']:.1f} seconds")
        
        except Exception as e:
            print(f"❌ Job detail error: {e}")
    
    print("\n🏁 Audio Processing Pipeline Demo Completed!")
    print("\n📋 Pipeline Summary:")
    print("   1️⃣  Preprocessing - Audio validation & format conversion")
    print("   2️⃣  Transcription - Speech-to-text conversion")
    print("   3️⃣  Compliance - BI/OJK regulatory checking")
    print("   4️⃣  PII Detection - Personal information identification")
    print("   5️⃣  PII Redaction - Data anonymization")
    print("   6️⃣  Synthesis - Text-to-speech generation")

if __name__ == "__main__":
    asyncio.run(demo_audio_processing())
