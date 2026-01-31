import asyncio
import requests
import json

# Base URL for API
BASE_URL = "http://localhost:8000"

async def demo_dictionary_context():
    """Demo dictionary and context management for Gemini integration"""
    
    print("📚 TalkBot Dictionary & Context Management Demo")
    print("=" * 60)
    
    # 1. Login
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
    
    # 2. Create Dictionaries
    print("\n📖 2. Creating Domain Dictionaries")
    
    dictionaries_data = [
        {
            "name": "Banking Terms",
            "description": "Common banking and financial terms",
            "category": "banking",
            "language": "id-ID",
            "priority": 3
        },
        {
            "name": "Customer Service",
            "description": "Customer service vocabulary and phrases",
            "category": "customer_service", 
            "language": "id-ID",
            "priority": 2
        },
        {
            "name": "Technical Terms",
            "description": "Technical and system-related terminology",
            "category": "technical",
            "language": "id-ID",
            "priority": 1
        }
    ]
    
    dict_ids = []
    
    for dict_data in dictionaries_data:
        try:
            response = requests.post(f"{BASE_URL}/dictionary/dictionaries", json=dict_data, headers=headers)
            if response.status_code == 200:
                dict_info = response.json()
                dict_ids.append(dict_info["id"])
                print(f"✅ Dictionary created: {dict_info['name']} (ID: {dict_info['id']})")
                print(f"   📂 Category: {dict_info['category']}")
                print(f"   🔢 Priority: {dict_info['priority']}")
            else:
                print(f"❌ Dictionary creation failed: {response.text}")
        except Exception as e:
            print(f"❌ Dictionary creation error: {e}")
    
    # 3. Add Dictionary Entries
    print("\n📝 3. Adding Dictionary Entries")
    
    # Banking terms
    banking_entries = [
        {
            "dictionary_id": dict_ids[0] if dict_ids else 1,
            "word": "rekening",
            "pronunciation": "re-ke-ning",
            "definition": "Account for storing money in bank",
            "context_tags": ["banking", "account"],
            "usage_examples": ["Saya ingin membuka rekening baru", "Berapa saldo rekening saya?"],
            "synonyms": ["akun"],
            "common_mishears": ["rekeking", "rekering", "rekeneng"],
            "word_type": "noun",
            "correction_weight": 2.0,
            "confidence_boost": 0.2
        },
        {
            "dictionary_id": dict_ids[0] if dict_ids else 1,
            "word": "tabungan",
            "pronunciation": "ta-bu-ngan",
            "definition": "Savings account",
            "context_tags": ["banking", "savings"],
            "usage_examples": ["Saya mau buka tabungan", "Bunga tabungan berapa persen?"],
            "synonyms": ["simpanan"],
            "common_mishears": ["tabugan", "tabungan", "tabunan"],
            "word_type": "noun",
            "correction_weight": 1.8,
            "confidence_boost": 0.15
        },
        {
            "dictionary_id": dict_ids[0] if dict_ids else 1,
            "word": "transfer",
            "pronunciation": "trans-fer",
            "definition": "Money transfer between accounts",
            "context_tags": ["banking", "transaction"],
            "usage_examples": ["Saya mau transfer uang", "Biaya transfer berapa?"],
            "synonyms": ["kirim uang"],
            "common_mishears": ["transper", "transver", "trensfer"],
            "word_type": "verb",
            "correction_weight": 1.5,
            "confidence_boost": 0.1
        }
    ]
    
    # Customer service terms
    cs_entries = [
        {
            "dictionary_id": dict_ids[1] if len(dict_ids) > 1 else 1,
            "word": "keluhan",
            "pronunciation": "ke-lu-han",
            "definition": "Customer complaint or issue",
            "context_tags": ["customer_service", "complaint"],
            "usage_examples": ["Saya ada keluhan tentang layanan", "Bagaimana cara menyampaikan keluhan?"],
            "synonyms": ["komplain", "aduan"],
            "common_mishears": ["keluahan", "keluan", "keluhen"],
            "word_type": "noun",
            "correction_weight": 1.7,
            "confidence_boost": 0.12
        },
        {
            "dictionary_id": dict_ids[1] if len(dict_ids) > 1 else 1,
            "word": "bantuan",
            "pronunciation": "ban-tu-an",
            "definition": "Help or assistance",
            "context_tags": ["customer_service", "help"],
            "usage_examples": ["Saya butuh bantuan", "Terima kasih atas bantuannya"],
            "synonyms": ["pertolongan", "dukungan"],
            "common_mishears": ["bantuwan", "bantuan", "bantuaan"],
            "word_type": "noun",
            "correction_weight": 1.3,
            "confidence_boost": 0.08
        }
    ]
    
    all_entries = banking_entries + cs_entries
    entry_ids = []
    
    for entry_data in all_entries:
        try:
            response = requests.post(f"{BASE_URL}/dictionary/entries", json=entry_data, headers=headers)
            if response.status_code == 200:
                entry_info = response.json()
                entry_ids.append(entry_info["id"])
                print(f"✅ Entry added: {entry_info['word']}")
                print(f"   📖 Definition: {entry_info['definition']}")
                print(f"   🔊 Pronunciation: {entry_info['pronunciation']}")
                print(f"   ⚖️  Weight: {entry_info['correction_weight']}")
                if entry_info['common_mishears']:
                    print(f"   🔄 Corrections: {', '.join(entry_info['common_mishears'])}")
                print()
            else:
                print(f"❌ Entry creation failed: {response.text}")
        except Exception as e:
            print(f"❌ Entry creation error: {e}")
    
    # 4. Create Context Templates
    print("\n📋 4. Creating Context Templates")
    
    templates_data = [
        {
            "name": "Banking Transcription Context",
            "description": "Context template for banking-related transcriptions",
            "template_text": """
This is a banking customer service call. Common topics include:
- Account opening and management
- Balance inquiries and transactions
- Credit and loan applications
- Payment and transfer services
- Card services and issues

Pay attention to financial terminology and ensure accuracy for:
- Account numbers and amounts
- Transaction types and fees
- Product names and features
            """,
            "variables": {"domain": "banking", "language": "indonesian"},
            "use_case": "transcription",
            "category": "banking",
            "priority": 3
        },
        {
            "name": "Gemini Banking Context",
            "description": "Gemini context for banking domain processing",
            "template_text": """
You are processing Indonesian banking customer service transcriptions.
Focus on accuracy for financial terms, amounts, and procedures.
Use domain knowledge to correct common speech recognition errors.
Maintain professional banking terminology throughout.
            """,
            "variables": {"model": "gemini", "domain": "banking"},
            "use_case": "gemini_context",
            "category": "banking",
            "priority": 2
        }
    ]
    
    template_ids = []
    
    for template_data in templates_data:
        try:
            response = requests.post(f"{BASE_URL}/dictionary/templates", json=template_data, headers=headers)
            if response.status_code == 200:
                template_info = response.json()
                template_ids.append(template_info["id"])
                print(f"✅ Template created: {template_info['name']}")
                print(f"   🎯 Use case: {template_info['use_case']}")
                print(f"   📂 Category: {template_info['category']}")
                print(f"   🔢 Priority: {template_info['priority']}")
                print()
            else:
                print(f"❌ Template creation failed: {response.text}")
        except Exception as e:
            print(f"❌ Template creation error: {e}")
    
    # 5. Generate Context for Gemini
    print("\n🧠 5. Generating Gemini Context")
    
    context_requests = [
        {
            "dictionaries": dict_ids[:2] if len(dict_ids) >= 2 else dict_ids,
            "templates": template_ids,
            "category": "banking",
            "use_case": "transcription",
            "max_words": 100,
            "include_examples": True
        },
        {
            "dictionaries": dict_ids,
            "templates": [template_ids[1]] if len(template_ids) > 1 else template_ids,
            "use_case": "gemini_context",
            "max_words": 150,
            "include_examples": False
        }
    ]
    
    context_ids = []
    
    for i, context_req in enumerate(context_requests, 1):
        print(f"\n🔍 Context Generation {i}: {context_req['use_case']}")
        
        try:
            response = requests.post(f"{BASE_URL}/dictionary/generate-context", json=context_req, headers=headers)
            if response.status_code == 200:
                result = response.json()
                context_ids.append(result["context_id"])
                
                print(f"✅ Context generated (ID: {result['context_id']})")
                print(f"   📊 Statistics:")
                print(f"      - Words included: {result['statistics']['word_count']}")
                print(f"      - Dictionaries used: {result['dictionaries_used']}")
                print(f"      - Templates used: {result['templates_used']}")
                print(f"      - Context size: {result['statistics']['context_size']} chars")
                print(f"      - Generation time: {result['statistics']['processing_time']:.3f}s")
                
                print(f"\n📝 Generated Gemini Context Preview:")
                context_preview = result['gemini_context'][:500] + "..." if len(result['gemini_context']) > 500 else result['gemini_context']
                print(context_preview)
                print()
                
            else:
                print(f"❌ Context generation failed: {response.text}")
        except Exception as e:
            print(f"❌ Context generation error: {e}")
    
    # 6. View Dictionary Statistics
    print("\n📊 6. Dictionary System Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/dictionary/stats", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            
            print("✅ System Overview:")
            print(f"   📚 Dictionaries: {stats['dictionaries']['total']} total, {stats['dictionaries']['active']} active")
            print(f"   📝 Total Words: {stats['dictionaries']['total_words']}")
            print(f"   📋 Templates: {stats['templates']['total']}")
            print(f"   🧠 Generated Contexts: {stats['contexts']['generated']}")
            
            print("\n📂 Categories:")
            for category in stats['categories']:
                print(f"   - {category['category']}: {category['dictionaries']} dicts, {category['words']} words")
        
    except Exception as e:
        print(f"❌ Stats error: {e}")
    
    # 7. View Generated Contexts
    print("\n📋 7. Generated Context History")
    
    try:
        response = requests.get(f"{BASE_URL}/dictionary/contexts?limit=5", headers=headers)
        if response.status_code == 200:
            contexts = response.json()
            
            print("✅ Recent Contexts:")
            for ctx in contexts:
                print(f"   🧠 {ctx['context_name']}")
                print(f"      Words: {ctx['word_count']}, Size: {ctx['context_size']} chars")
                print(f"      Dicts: {ctx['dictionaries_used']}, Templates: {ctx['templates_used']}")
                print(f"      Generated: {ctx['created_at']}")
                print(f"      Usage: {ctx['used_in_processing']} times, Success: {ctx['success_rate']:.1%}")
                print()
    
    except Exception as e:
        print(f"❌ Context history error: {e}")
    
    print("\n🏁 Dictionary & Context Management Demo Completed!")
    print("\n📋 System Summary:")
    print("   1️⃣  Dictionary Management - Domain-specific vocabularies")
    print("   2️⃣  Word Entries - Pronunciation, definitions, corrections")
    print("   3️⃣  Context Templates - Reusable context patterns")
    print("   4️⃣  Gemini Integration - AI-ready context generation")
    print("   5️⃣  Audio Processing - Enhanced transcription accuracy")
    print("   6️⃣  Correction Engine - Common mishear corrections")
    print("\n🎯 Use Cases:")
    print("   • Improve speech-to-text accuracy with domain knowledge")
    print("   • Provide Gemini with relevant context for better processing")
    print("   • Correct common pronunciation errors automatically")
    print("   • Maintain consistent terminology across conversations")

if __name__ == "__main__":
    asyncio.run(demo_dictionary_context())
