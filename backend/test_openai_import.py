"""
Quick test to verify OpenAI SDK is installed and imports work
Run: python test_openai_import.py
"""

def test_openai_imports():
    try:
        from openai import AsyncOpenAI, OpenAIError, APIError, RateLimitError, APIConnectionError, APITimeoutError
        print("[PASS] All OpenAI imports successful")
        print("[PASS] AsyncOpenAI class:", AsyncOpenAI)
        print("[PASS] OpenAIError class:", OpenAIError)
        print("[PASS] APIError class:", APIError)
        print("[PASS] RateLimitError class:", RateLimitError)
        print("[PASS] APIConnectionError class:", APIConnectionError)
        print("[PASS] APITimeoutError class:", APITimeoutError)
        return True
    except ImportError as e:
        print("[FAIL] Import failed:", e)
        return False

def test_openai_version():
    try:
        import openai
        print("[PASS] OpenAI SDK version:", openai.__version__)
        return True
    except Exception as e:
        print("[FAIL] Version check failed:", e)
        return False

def test_client_initialization():
    try:
        from openai import AsyncOpenAI
        import os

        # Test client initialization (without actual API key)
        client = AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY", "test-key"),
            timeout=30.0,
            max_retries=2
        )
        print("[PASS] AsyncOpenAI client initialized:", type(client))
        print("[PASS] Client base_url:", client.base_url)
        return True
    except Exception as e:
        print("[FAIL] Client initialization failed:", e)
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Testing OpenAI SDK installation...")
    print("=" * 60)
    print()

    success = True

    print("1. Testing imports...")
    if not test_openai_imports():
        success = False
    print()

    print("2. Testing version...")
    if not test_openai_version():
        success = False
    print()

    print("3. Testing client initialization...")
    if not test_client_initialization():
        success = False
    print()

    print("=" * 60)
    if success:
        print("[SUCCESS] ALL TESTS PASSED - OpenAI SDK is ready for use!")
    else:
        print("[ERROR] SOME TESTS FAILED - Check errors above")
    print("=" * 60)
