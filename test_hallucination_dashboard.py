#!/usr/bin/env python3
"""
Test script for the NovaOps hallucination web dashboard
Validates that the dashboard loads correctly and can access hallucination data
"""

import sys
import requests
import webbrowser
import time
import json
from datetime import datetime
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent))

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*80)
    print(f" {text}")
    print("="*80)

def test_web_dashboard():
    """Test the hallucination web dashboard"""
    print_header("Testing Hallucination Web Dashboard")
    
    # Check if the web server is running
    try:
        # Test the stats API endpoint
        response = requests.get('http://localhost:5000/api/hallucinations/stats', timeout=2)
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print("✅ Web dashboard is running and API is accessible")
                print(f"✅ Found {data['stats']['total']} hallucination records")
                
                # Print some stats
                stats = data['stats']
                print(f"   - Reviewed: {stats['reviewed']} ({stats['review_percentage']:.1f}%)")
                print("   - Types:")
                for type_name, count in stats['by_type'].items():
                    if count > 0:
                        print(f"     - {type_name}: {count}")
                
                # Try to open the dashboard in a browser
                print("\nOpening hallucination dashboard in your default browser...")
                webbrowser.open('http://localhost:5000/hallucinations')
                return True
            else:
                print(f"❌ API error: {data.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            print("Is the web dashboard running? Start it with: python web_dashboard.py")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to web dashboard")
        print("Is the web dashboard running? Start it with: python web_dashboard.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_hallucination_detection():
    """Test hallucination detection via API"""
    print_header("Testing Hallucination Detection API")
    
    # Sample text with potential hallucinations
    test_text = """
    The first computer, the ENIAC, was invented in 1922 and could perform 5 trillion calculations per second.
    It was powered by steam and required 20,000 vacuum tubes. The programming was done using punched cards
    made of titanium, which were more durable than the traditional paper cards.
    """
    
    try:
        # Test the detection API endpoint
        response = requests.post(
            'http://localhost:5000/api/hallucinations/test',
            json={'content': test_text},
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"✅ API request successful")
                
                if data['detected']:
                    print(f"✅ Detected {len(data['records'])} hallucinations as expected")
                    
                    # Print detected hallucinations
                    for i, record in enumerate(data['records']):
                        print(f"\n🔍 Hallucination #{i+1}:")
                        print(f"   Type: {record['hallucination_type']}")
                        print(f"   Confidence: {record['confidence']}")
                        print(f"   Content: \"{record['content']}\"")
                        if record.get('corrected_content'):
                            print(f"   Correction: \"{record['corrected_content']}\"")
                else:
                    print("❓ No hallucinations detected (unexpected)")
                
                return True
            else:
                print(f"❌ API error: {data.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ HTTP error: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to web dashboard")
        print("Is the web dashboard running? Start it with: python web_dashboard.py")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    # Run the tests
    dashboard_running = test_web_dashboard()
    
    # If dashboard is running, test the detection API
    if dashboard_running:
        time.sleep(1)  # Brief pause to ensure all endpoints are ready
        test_hallucination_detection()
    else:
        print("\nPlease start the web dashboard with 'python web_dashboard.py' and run this test again.")
