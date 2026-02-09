#!/usr/bin/env python3
"""
OpenAI Integration Verification Script
Verifies that all OpenAI SDK imports and dependencies are correctly installed.
"""

import sys
from pathlib import Path

def verify_imports():
    """Verify all required imports work correctly."""
    print("=" * 60)
    print("OpenAI Integration Verification")
    print("=" * 60)

    # Test 1: Basic OpenAI imports
    print("\n[1/5] Testing OpenAI SDK imports...")
    try:
        from openai import AsyncOpenAI, OpenAIError, APIError, RateLimitError, APIConnectionError, APITimeoutError
        print("[PASS] OpenAI SDK imports successful")
    except ImportError as e:
        print(f"[FAIL] OpenAI SDK import failed: {e}")
        return False

    # Test 2: Tiktoken
    print("\n[2/5] Testing tiktoken imports...")
    try:
        import tiktoken
        print("[PASS] tiktoken imports successful")
    except ImportError as e:
        print(f"[FAIL] tiktoken import failed: {e}")
        return False

    # Test 3: Tenacity
    print("\n[3/5] Testing tenacity imports...")
    try:
        import tenacity
        print("[PASS] tenacity imports successful")
    except ImportError as e:
        print(f"[FAIL] tenacity import failed: {e}")
        return False

    # Test 4: httpx
    print("\n[4/5] Testing httpx imports...")
    try:
        import httpx
        print(f"[PASS] httpx {httpx.__version__} imports successful")
    except ImportError as e:
        print(f"[FAIL] httpx import failed: {e}")
        return False

    # Test 5: AI Service
    print("\n[5/5] Testing AI Service imports...")
    try:
        from app.services.ai_service import OpenAIService
        print("[PASS] AI Service imports successful")
    except ImportError as e:
        print(f"[FAIL] AI Service import failed: {e}")
        return False

    print("\n" + "=" * 60)
    print("[SUCCESS] ALL VERIFICATIONS PASSED")
    print("=" * 60)
    print("\nYour backend is ready to use OpenAI integration!")
    return True

if __name__ == "__main__":
    success = verify_imports()
    sys.exit(0 if success else 1)
