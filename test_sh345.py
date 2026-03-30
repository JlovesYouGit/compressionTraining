"""
Test script for SH345 cryptographic implementation
Tests all components and the complete SH345 file format
"""

import os
import sys
import time
import secrets
from sh345_generator import SH345Generator

def test_individual_components():
    """Test individual cryptographic components"""
    print("=" * 60)
    print("Testing Individual Cryptographic Components")
    print("=" * 60)
    
    try:
        from kyber_impl import Kyber
        from sphincsplus_impl import SPHINCSPlus
        from aes512_impl import AES512
        from argon2_impl import Argon2
        from vdf_impl import VDF
        from entropy_explosion import EntropyExplosion
        
        # Test Kyber
        print("\n1. Testing Kyber Lattice-Based Encryption...")
        kyber = Kyber(512)
        pk, sk = kyber.keygen()
        test_msg = b"Kyber test message"
        ciphertext, shared_secret_enc = kyber.encapsulate(pk)
        shared_secret_dec = kyber.decapsulate(ciphertext, sk)
        assert shared_secret_enc == shared_secret_dec, "Kyber shared secrets don't match"
        print("   ✓ Kyber encryption/decryption successful")
        
        # Test SPHINCS+
        print("\n2. Testing SPHINCS+ Hash-Based Signatures...")
        sphincs = SPHINCSPlus(128)
        sp_pk, sp_sk = sphincs.keygen()
        test_message = b"SPHINCS+ test message"
        signature = sphincs.sign(test_message, sp_sk)
        is_valid = sphincs.verify(test_message, signature, sp_pk)
        assert is_valid, "SPHINCS+ signature verification failed"
        print("   ✓ SPHINCS+ signing/verification successful")
        
        # Test AES-512
        print("\n3. Testing AES-512 Style Encryption...")
        aes512 = AES512()
        key = aes512.generate_key()
        plaintext = b"AES-512 test message for encryption"
        ciphertext = aes512.encrypt(plaintext, key)
        decrypted = aes512.decrypt(ciphertext, key)
        assert plaintext == decrypted, "AES-512 decryption failed"
        print("   ✓ AES-512 encryption/decryption successful")
        
        # Test Argon2
        print("\n4. Testing Argon2 Memory-Hard Function...")
        argon2 = Argon2(time_cost=1, memory_cost=1024, parallelism=2)
        password = "test_password_123"
        hash_val = argon2.hash(password)
        is_valid = argon2.verify(password, hash_val)
        assert is_valid, "Argon2 verification failed"
        print("   ✓ Argon2 hashing/verification successful")
        
        # Test VDF
        print("\n5. Testing Verifiable Delay Function...")
        vdf = VDF(128)
        test_input = b"VDF test input"
        output, proof = vdf.evaluate(test_input, difficulty=100)
        is_valid = vdf.verify(test_input, output, proof)
        assert is_valid, "VDF verification failed"
        print("   ✓ VDF evaluation/verification successful")
        
        # Test Entropy Explosion
        print("\n6. Testing Entropy Explosion...")
        entropy = EntropyExplosion(256)
        massive_key = entropy.generate_massive_key(bits=256)
        assert len(massive_key) == 32, "Entropy explosion key size incorrect"
        print(f"   ✓ Entropy explosion generated {len(massive_key)*8}-bit key")
        
        print("\n✅ All individual components working correctly!")
        return True
        
    except Exception as e:
        print(f"\n❌ Component test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_sh345_file_format():
    """Test complete SH345 file format"""
    print("\n" + "=" * 60)
    print("Testing SH345 File Format")
    print("=" * 60)
    
    try:
        # Initialize SH345 generator
        print("\n1. Initializing SH345 Generator...")
        generator = SH345Generator(security_level=256)
        print("   ✓ SH345 generator initialized")
        
        # Test data
        test_data = b"This is a test message for SH345 file format. " \
                   b"It contains various characters and should be " \
                   b"properly encrypted and protected with all the " \
                   b"advanced cryptographic components."
        
        # Generate SH345 file
        print("\n2. Generating SH345 file...")
        filename = "test_output.sh345"
        start_time = time.time()
        
        file_info = generator.generate_sh345_file(
            data=test_data,
            filename=filename,
            vdf_difficulty=500  # Small difficulty for testing
        )
        
        generation_time = time.time() - start_time
        print(f"   ✓ SH345 file generated in {generation_time:.2f} seconds")
        print(f"   Original size: {file_info['original_size']} bytes")
        print(f"   File size: {file_info['file_size']} bytes")
        print(f"   Security level: {file_info['security_level']} bits")
        
        # Verify SH345 file
        print("\n3. Verifying SH345 file...")
        verification = generator.verify_sh345_file(filename)
        assert verification['valid'], f"File verification failed: {verification.get('error', 'Unknown error')}"
        print("   ✓ SH345 file verification successful")
        
        # Get file info
        print("\n4. Getting file information...")
        info = generator.get_file_info(filename)
        print(f"   ✓ File info retrieved: {info['security_level']}-bit security")
        
        print("\n✅ SH345 file format working correctly!")
        
        # Clean up
        if os.path.exists(filename):
            os.remove(filename)
            print("   ✓ Test file cleaned up")
        
        return True
        
    except Exception as e:
        print(f"\n❌ SH345 file test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_performance():
    """Test performance of different security levels"""
    print("\n" + "=" * 60)
    print("Performance Testing")
    print("=" * 60)
    
    security_levels = [128, 192, 256]
    data_sizes = [1024, 4096, 16384]  # 1KB, 4KB, 16KB
    
    try:
        for security_level in security_levels:
            print(f"\nTesting {security_level}-bit security level:")
            
            generator = SH345Generator(security_level=security_level)
            
            for data_size in data_sizes:
                test_data = secrets.token_bytes(data_size)
                filename = f"perf_test_{security_level}_{data_size}.sh345"
                
                start_time = time.time()
                file_info = generator.generate_sh345_file(
                    data=test_data,
                    filename=filename,
                    vdf_difficulty=200  # Small for performance testing
                )
                generation_time = time.time() - start_time
                
                throughput = (data_size / (1024*1024)) / generation_time
                
                print(f"  {data_size:5d} bytes: {generation_time:6.2f}s, "
                      f"{throughput:6.2f} MB/s, "
                      f"file size: {file_info['file_size']} bytes")
                
                # Clean up
                if os.path.exists(filename):
                    os.remove(filename)
        
        print("\n✅ Performance testing completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Performance test failed: {str(e)}")
        return False

def test_security_features():
    """Test security features and edge cases"""
    print("\n" + "=" * 60)
    print("Security Features Testing")
    print("=" * 60)
    
    try:
        generator = SH345Generator(security_level=256)
        
        # Test 1: File tampering detection
        print("\n1. Testing file tampering detection...")
        test_data = b"Original test data"
        filename = "tamper_test.sh345"
        
        file_info = generator.generate_sh345_file(test_data, filename, vdf_difficulty=100)
        
        # Tamper with file
        with open(filename, 'r+b') as f:
            f.seek(100)  # Go to middle of file
            f.write(b'XXXX')  # Corrupt some bytes
        
        verification = generator.verify_sh345_file(filename)
        assert not verification['valid'], "Tampered file should fail verification"
        print("   ✓ File tampering detected")
        
        # Clean up
        if os.path.exists(filename):
            os.remove(filename)
        
        # Test 2: Different security levels
        print("\n2. Testing different security levels...")
        for level in [128, 192, 256]:
            gen = SH345Generator(security_level=level)
            test_file = f"security_test_{level}.sh345"
            
            info = gen.generate_sh345_file(b"test", test_file, vdf_difficulty=50)
            verification = gen.verify_sh345_file(test_file)
            
            assert verification['valid'], f"Security level {level} failed"
            assert verification['security_level'] == level, "Security level mismatch"
            
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
        
        print("   ✓ All security levels working correctly")
        
        # Test 3: VDF difficulty scaling
        print("\n3. Testing VDF difficulty scaling...")
        difficulties = [100, 500, 1000]
        
        for difficulty in difficulties:
            test_file = f"vdf_test_{difficulty}.sh345"
            
            start_time = time.time()
            info = generator.generate_sh345_file(b"vdf test", test_file, difficulty)
            generation_time = time.time() - start_time
            
            verification = generator.verify_sh345_file(test_file)
            assert verification['valid'], f"VDF difficulty {difficulty} failed"
            
            print(f"   Difficulty {difficulty:4d}: {generation_time:6.2f}s")
            
            # Clean up
            if os.path.exists(test_file):
                os.remove(test_file)
        
        print("   ✓ VDF difficulty scaling working")
        
        print("\n✅ Security features testing completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Security features test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("SH345 Cryptographic Implementation Test Suite")
    print("=" * 60)
    
    tests = [
        ("Individual Components", test_individual_components),
        ("SH345 File Format", test_sh345_file_format),
        ("Performance", test_performance),
        ("Security Features", test_security_features)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"\n✅ {test_name} PASSED")
            else:
                print(f"\n❌ {test_name} FAILED")
        except Exception as e:
            print(f"\n❌ {test_name} FAILED with exception: {str(e)}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! SH345 implementation is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
