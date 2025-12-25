import requests
import json

API_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    print("\n" + "="*60)
    print("Testing Health Endpoint")
    print("="*60)
    
    response = requests.get(f"{API_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_password(password):
    """Test password prediction"""
    print("\n" + "="*60)
    print(f"Testing Password: {password}")
    print("="*60)
    
    response = requests.post(
        f"{API_URL}/predict",
        json={"password": password}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f" Strength: {result['strength']}")
        print(f" Level: {result['strength_level']}/4")
        print(f"\nPredictions from all models:")
        for model, prediction in result['predictions'].items():
            print(f"  {model:25} → {prediction}")
        
        print(f"\nKey Features:")
        features = result['features']
        print(f"  Length: {features['length']}")
        print(f"  Entropy: {features['entropy']:.2f}")
        print(f"  Character Types: {features['char_type_count']}")
        print(f"  Has Special Chars: {'Yes' if features['has_special'] else 'No'}")
    else:
        print(f" Error: {response.status_code}")
        print(response.json())

def main():
    print("\n Password Strength API Testing")
    print("="*60)
    
    # Test health
    try:
        test_health()
    except Exception as e:
        print(f" Health check failed: {e}")
        print("\nMake sure the API server is running on port 5000!")
        print("Run: python3 complete_integration.py --api --port 5000")
        return
    test_passwords = [
        "12345",
        "password",
        "Password1",
        "MyP@ssw0rd",
        "Tr0ub4dor&3",
        "xK9$mP2#vL8@nQ5"
    ]
    
    for pwd in test_passwords:
        test_password(pwd)
    
    print("\n" + "="*60)
    print(" All tests completed!")
    print("="*60)

if __name__ == "__main__":
    main()