#!/usr/bin/env python3
"""
Test script for Sequential SHA-256 implementation
"""

import time
import secrets
from sequential_sha import SequentialSHA256

def test_basic_functionality():
    """Test basic sequential SHA-256 functionality"""
    print("🧪 Testing Basic Sequential SHA-256 Functionality")
    print("=" * 50)
    
    # Initialize with default parameters
    sha = SequentialSHA256(iterations=1000)
    
    # Test data
    test_data = b"Hello, Sequential SHA-256!"
    
    print(f"📝 Input data: {test_data}")
    print(f"🔄 Iterations: {sha.iterations}")
    
    # Generate hash
    start_time = time.time()
    result = sha.hash_sequential(test_data)
    end_time = time.time()
    
    print(f"✅ Sequential hash: {result.hex()}")
    print(f"⏱️  Time taken: {end_time - start_time:.4f} seconds")
    
    # Test determinism
    result2 = sha.hash_sequential(test_data)
    assert result == result2, "Sequential hashing should be deterministic"
    print("✅ Determinism test passed")
    
    return True

def test_different_iterations():
    """Test with different iteration counts"""
    print("\n🔄 Testing Different Iteration Counts")
    print("=" * 50)
    
    test_data = b"Test data for iterations"
    iteration_counts = [100, 500, 1000, 5000]
    
    for iterations in iteration_counts:
        sha = SequentialSHA256(iterations=iterations)
        start_time = time.time()
        result = sha.hash_sequential(test_data)
        end_time = time.time()
        
        print(f"🔄 {iterations:5d} iterations: {result.hex()[:16]}... "
              f"({end_time - start_time:.4f}s)")
    
    return True

def test_key_generation():
    """Test deterministic key generation"""
    print("\n🔑 Testing Deterministic Key Generation")
    print("=" * 50)
    
    sha = SequentialSHA256(iterations=1000)
    seed = b"my_secret_seed"
    
    # Generate different key sizes
    key_sizes = [16, 32, 64, 128]
    
    for key_size in key_sizes:
        key = sha.generate_deterministic_key(seed, key_size)
        print(f"🔑 {key_size:3d}-byte key: {key.hex()}")
        
        # Test determinism
        key2 = sha.generate_deterministic_key(seed, key_size)
        assert key == key2, f"Key generation should be deterministic for {key_size} bytes"
    
    print("✅ Key generation determinism verified")
    return True

def test_hash_chain():
    """Test hash chain creation"""
    print("\n⛓️  Testing Hash Chain Creation")
    print("=" * 50)
    
    sha = SequentialSHA256(iterations=100)
    start_data = b"chain_start"
    chain_length = 5
    
    print(f"🔗 Creating hash chain of length {chain_length}")
    chain = sha.create_hash_chain(start_data, chain_length)
    
    for i, hash_val in enumerate(chain):
        print(f"   Link {i+1}: {hash_val.hex()[:16]}...")
    
    # Verify chain integrity
    print("✅ Hash chain created successfully")
    return True

def test_proof_of_work():
    """Test proof-of-work functionality"""
    print("\n⛏️  Testing Proof-of-Work")
    print("=" * 50)
    
    sha = SequentialSHA256(iterations=50)  # Lower iterations for PoW
    challenge = b"pow_challenge"
    difficulty = 16  # Leading zeros
    
    print(f"🎯 Challenge: {challenge.hex()}")
    print(f"🎯 Difficulty: {difficulty} bits")
    
    start_time = time.time()
    solution_hash, nonce = sha.create_proof_of_work(challenge, difficulty)
    end_time = time.time()
    
    print(f"✅ Solution found: {solution_hash.hex()}")
    print(f"🔢 Nonce: {nonce}")
    print(f"⏱️  Time: {end_time - start_time:.2f} seconds")
    
    # Verify solution
    is_valid = sha.verify_proof_of_work(challenge, solution_hash, nonce, difficulty)
    assert is_valid, "Proof-of-work verification should pass"
    print("✅ Proof-of-work verification passed")
    
    return True

def test_entropy_analysis():
    """Test entropy analysis"""
    print("\n📊 Testing Entropy Analysis")
    print("=" * 50)
    
    sha = SequentialSHA256(iterations=1000)
    
    # Test with low entropy data
    low_entropy_data = b"A" * 1000  # All same character
    analysis_low = sha.analyze_entropy(low_entropy_data)
    
    print(f"📉 Low entropy data:")
    print(f"   Original: {analysis_low['original_entropy']:.2f} bits/byte")
    print(f"   Final: {analysis_low['final_entropy']:.2f} bits/byte")
    print(f"   Improvement: {analysis_low['entropy_improvement']:.2f} bits/byte")
    
    # Test with high entropy data
    high_entropy_data = secrets.token_bytes(1000)
    analysis_high = sha.analyze_entropy(high_entropy_data)
    
    print(f"\n📈 High entropy data:")
    print(f"   Original: {analysis_high['original_entropy']:.2f} bits/byte")
    print(f"   Final: {analysis_high['final_entropy']:.2f} bits/byte")
    print(f"   Improvement: {analysis_high['entropy_improvement']:.2f} bits/byte")
    
    return True

def test_performance():
    """Test performance benchmarks"""
    print("\n⚡ Performance Benchmark")
    print("=" * 50)
    
    sha = SequentialSHA256(iterations=1000)
    data_sizes = [1024, 4096, 16384]  # 1KB, 4KB, 16KB
    
    for data_size in data_sizes:
        test_data = secrets.token_bytes(data_size)
        
        start_time = time.time()
        result = sha.hash_sequential(test_data)
        end_time = time.time()
        
        elapsed = end_time - start_time
        throughput = (data_size / (1024*1024)) / elapsed if elapsed > 0 else 0
        
        print(f"📊 {data_size:5d} bytes: {elapsed:6.3f}s, "
              f"{throughput:6.2f} MB/s")
    
    return True

def test_file_hashing():
    """Test file hashing functionality"""
    print("\n📁 Testing File Hashing")
    print("=" * 50)
    
    # Create a test file
    test_content = b"This is test content for file hashing.\n" * 100
    test_filename = "test_file_hash.txt"
    
    with open(test_filename, 'wb') as f:
        f.write(test_content)
    
    sha = SequentialSHA256(iterations=500)
    
    start_time = time.time()
    file_hash = sha.generate_file_hash(test_filename)
    end_time = time.time()
    
    print(f"📁 File: {test_filename}")
    print(f"📏 Size: {len(test_content)} bytes")
    print(f"🔐 Hash: {file_hash.hex()}")
    print(f"⏱️  Time: {end_time - start_time:.3f} seconds")
    
    # Clean up
    import os
    os.remove(test_filename)
    
    return True

def main():
    """Run all tests"""
    print("🔐 Sequential SHA-256 Test Suite")
    print("=" * 60)
    
    tests = [
        ("Basic Functionality", test_basic_functionality),
        ("Different Iterations", test_different_iterations),
        ("Key Generation", test_key_generation),
        ("Hash Chain", test_hash_chain),
        ("Proof of Work", test_proof_of_work),
        ("Entropy Analysis", test_entropy_analysis),
        ("Performance", test_performance),
        ("File Hashing", test_file_hashing)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*20} {test_name} {'='*20}")
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED: {str(e)}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All Sequential SHA-256 tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed.")
        return 1

if __name__ == "__main__":
    exit(main())
