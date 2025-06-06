"""
NovaOps API Integration Test & Setup Guide
Tests all API integrations and provides setup instructions
"""

import asyncio
import os
from datetime import datetime
from pathlib import Path
import json

# Import API config
from config.api_config import get_api_config, check_apis

# Import integrations
from integrations.stripe_integration import get_stripe_integration
from integrations.gmail_api import get_gmail_api
from core.brain_integration import get_brain
from core.executive_dashboard import get_executive_dashboard

def print_header(title: str):
    """Print section header"""
    print("\n" + "="*60)
    print(f"🚀 {title}")
    print("="*60)

async def test_all_integrations():
    """Test all API integrations and provide setup guide"""
    print("\n🌟 NOVAOPS API INTEGRATION TEST & SETUP")
    print("="*60)
    
    # 1. Check API Configuration Status
    print_header("API Configuration Status")
    
    config = get_api_config()
    api_status = await check_apis()
    
    total_apis = len(config)
    configured_apis = sum(1 for status in api_status.values() if status)
    required_apis = {'openai', 'discord', 'github', 'notion'}
    required_configured = sum(1 for api in required_apis if api in api_status and api_status[api])
    
    status_summary = {
        'summary': {
            'total_apis': total_apis,
            'configured': configured_apis,
            'percentage': (configured_apis / total_apis * 100) if total_apis > 0 else 0,
            'required_total': len(required_apis),
            'required_configured': required_configured,
            'all_required_ready': required_configured == len(required_apis)
        },
        'missing_required': [
            api for api in required_apis 
            if api not in api_status or not api_status[api]
        ]
    }
    
    print(f"\n📊 Overall Status:")
    print(f"   Total APIs: {status_summary['summary']['total_apis']}")
    print(f"   Configured: {status_summary['summary']['configured']} ({status_summary['summary']['percentage']:.1f}%)")
    print(f"   Required APIs: {status_summary['summary']['required_configured']}/{status_summary['summary']['required_total']}")
    
    if not status_summary['summary']['all_required_ready']:
        print(f"\n❌ Missing Required APIs:")
        for api in status_summary['missing_required']:
            print(f"   - {api}")
    
    # 2. Test Individual APIs
    print_header("Individual API Tests")
    
    # OpenAI
    print("\n1️⃣ OpenAI API:")
    openai_key = config['openai']['api_key']
    if openai_key:
        print(f"   ✅ API Key configured: {openai_key[:20]}...")
        # Test connection would go here
    else:
        print("   ❌ Not configured")
        print("   📝 Setup: Set OPENAI_API_KEY in .env file")
    
    # Discord
    print("\n2️⃣ Discord Bot:")
    discord_token = config['discord']['token']
    if discord_token:
        print(f"   ✅ Bot token configured: {discord_token[:20]}...")
    else:
        print("   ❌ Not configured")
        print("   📝 Setup: Set DISCORD_TOKEN in .env file")
    
    # Gmail
    print("\n3️⃣ Gmail API:")
    gmail_creds = Path("config/gmail_credentials.json")
    if gmail_creds.exists():
        print("   ✅ Credentials file found")
        # Test Gmail API
        try:
            gmail = await get_gmail_api()
            if hasattr(gmail, 'service') and gmail.service:
                print("   ✅ Gmail API authenticated")
            else:
                print("   ⚠️ Gmail API needs authentication")
                print("   📝 Run: python integrations/gmail_api.py to authenticate")
        except Exception as e:
            print(f"   ❌ Gmail API error: {e}")
    else:
        print("   ❌ Credentials file not found")
        print("   📝 Setup:")
        print("      1. Go to https://console.cloud.google.com")
        print("      2. Create project and enable Gmail API")
        print("      3. Create OAuth2 credentials")
        print("      4. Download and save as config/gmail_credentials.json")
    
    # Stripe
    print("\n4️⃣ Stripe Payments:")
    stripe_key = os.getenv("STRIPE_API_KEY")
    if stripe_key:
        print(f"   ✅ API Key configured: {stripe_key[:20]}...")
        stripe_int = await get_stripe_integration()
        if stripe_int.enabled:
            print("   ✅ Stripe integration active")
        else:
            print("   ❌ Stripe integration failed to initialize")
    else:
        print("   ❌ Not configured")
        print("   📝 Setup:")
        print("      1. Create account at https://stripe.com")
        print("      2. Get API keys from dashboard")
        print("      3. Set STRIPE_API_KEY and STRIPE_WEBHOOK_SECRET in .env")
    
    # MongoDB
    print("\n5️⃣ MongoDB:")
    mongodb_uri = os.getenv("MONGODB_URI")
    if mongodb_uri:
        print(f"   ✅ URI configured: {mongodb_uri[:30]}...")
        # Test connection would go here
    else:
        print("   ❌ Not configured")
        print("   📝 Setup:")
        print("      1. Create free cluster at https://cloud.mongodb.com")
        print("      2. Get connection string")
        print("      3. Set MONGODB_URI in .env file")
    
    # 3. Setup Instructions
    print_header("Quick Setup Guide")
    
    print("\n📋 Required APIs (must configure):")
    print("   1. OpenAI - For AI capabilities")
    print("   2. Discord - For bot communication")
    print("   3. Gmail - For email integration")
    print("   4. Stripe - For payment processing")
    print("   5. MongoDB - For data persistence")
    
    print("\n📋 Optional APIs (nice to have):")
    print("   1. Twilio - SMS notifications")
    print("   2. AWS - Cloud storage & services")
    print("   3. Google Analytics - Usage tracking")
    print("   4. Mailchimp - Email marketing")
    print("   5. Sentry - Error tracking")
    
    # 4. Generate .env template
    print_header("Environment Setup")
    
    env_file = Path(".env")
    env_template = Path(".env.template")
    
    if not env_file.exists():
        print("\n⚠️ No .env file found!")
        print("📝 Creating template...")
        
        # Generate template content
        template_content = """# NovaOps Environment Configuration

# OpenAI API
OPENAI_API_KEY=
OPENAI_ORG_ID=

# Discord Bot
DISCORD_BOT_TOKEN=
DISCORD_GUILD_ID=

# GitHub Integration
GITHUB_TOKEN=
GITHUB_REPO=

# Notion Integration
NOTION_TOKEN=
NOTION_DATABASE_ID=

# Stripe Integration
STRIPE_API_KEY=
STRIPE_WEBHOOK_SECRET=

# MongoDB
MONGODB_URI=
"""
        
        with open(env_template, 'w') as f:
            f.write(template_content)
        print(f"✅ Created {env_template}")
        print("📝 Copy to .env and fill in your API keys")
    else:
        print("\n✅ .env file exists")
    
    # 5. Test Brain Integration
    print_header("NovaOps Brain Integration")
    
    brain = await get_brain()
    brain_health = brain.get_brain_health()
    
    print(f"\n🧠 Brain Status:")
    print(f"   Module Availability: {brain_health['availability_percentage']:.1f}%")
    print(f"   Active Modules: {brain_health['active_modules']}/{brain_health['total_modules']}")
    
    # 6. Next Steps
    print_header("Next Steps")
    
    missing_count = len(status_summary['missing_required'])
    if missing_count > 0:
        print(f"\n⚠️ Configure {missing_count} missing required APIs:")
        for i, api in enumerate(status_summary['missing_required'], 1):
            print(f"   {i}. {api}")
    
    print("\n📋 Remaining Tasks:")
    print("   1. Configure missing APIs in .env file")
    print("   2. Set up Gmail OAuth authentication")
    print("   3. Configure Stripe webhook endpoint")
    print("   4. Test Discord bot connection")
    print("   5. Set up MongoDB database")
    print("   6. Configure production deployment")
    print("   7. Set up monitoring and logging")
    print("   8. Create API documentation")
    
    # 7. Generate Integration Report
    print_header("Integration Report")
    
    report = {
        "generated_at": datetime.now().isoformat(),
        "api_status": status_summary,
        "brain_health": brain_health,
        "setup_checklist": {
            "env_file": env_file.exists(),
            "gmail_credentials": gmail_creds.exists(),
            "required_apis_ready": status_summary['summary']['all_required_ready']
        },
        "recommendations": []
    }
    
    # Add recommendations
    if not status_summary['summary']['all_required_ready']:
        report['recommendations'].append("Configure all required APIs before deployment")
    
    if brain_health['availability_percentage'] < 80:
        report['recommendations'].append("Some NovaOps modules are not available - check dependencies")
    
    # Save report
    report_file = Path("integration_report.json")
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Full report saved to: {report_file}")
    print("\n✨ Integration test complete!")
    
    return status_summary

# Create quick setup scripts
def create_setup_scripts():
    """Create helper setup scripts"""
    
    # Create setup script for Gmail
    gmail_setup = '''#!/usr/bin/env python3
"""Gmail API Setup Helper"""
import os
import asyncio
from integrations.gmail_api import get_gmail_api

async def setup_gmail():
    print("Setting up Gmail API...")
    gmail = await get_gmail_api()

    if gmail.service:
        print("✅ Gmail API already authenticated!")
    else:
        print("Starting authentication flow...")
        print("A browser window will open for Google authentication")
        # The get_gmail_api() call will trigger auth flow if needed

    print("\\nSetup complete!")

if __name__ == "__main__":
    asyncio.run(setup_gmail())
'''
    
    with open("setup_gmail.py", "w", encoding="utf-8") as f:
        f.write(gmail_setup)
    
    # Create webhook setup for Stripe
    stripe_webhook = '''#!/usr/bin/env python3
"""Stripe Webhook Setup Helper"""

print("Stripe Webhook Setup")
print("="*50)
print("\\n1. Go to https://dashboard.stripe.com/webhooks")
print("2. Click 'Add endpoint'")
print("3. Enter your endpoint URL:")
print("   Production: https://yourdomain.com/webhooks/stripe")
print("   Testing: Use ngrok - https://[id].ngrok.io/webhooks/stripe")
print("\\n4. Select events:")
print("   - payment_intent.succeeded")
print("   - customer.subscription.created")
print("   - customer.subscription.deleted")
print("   - invoice.payment_succeeded")
print("\\n5. Copy the signing secret")
print("6. Set STRIPE_WEBHOOK_SECRET in your .env file")
print("\\nFor local testing:")
print("  stripe listen --forward-to localhost:5000/webhooks/stripe")
'''
    
    with open("setup_stripe_webhook.py", "w", encoding="utf-8") as f:
        f.write(stripe_webhook)
    
    print("\n📝 Created setup helper scripts:")
    print("   - setup_gmail.py")
    print("   - setup_stripe_webhook.py")

if __name__ == "__main__":
    # Run integration test
    asyncio.run(test_all_integrations())
    
    # Create setup scripts
    create_setup_scripts() 