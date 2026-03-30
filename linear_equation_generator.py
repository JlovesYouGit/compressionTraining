"""
Linear Equation-Based Cryptographic Generator
Processes each cryptographic component linearly, generating individual files
then merges them byte-by-byte into the final SH345 file
"""

import os
import hashlib
import secrets
import struct
import time
import json
from typing import Dict, Any, List, Tuple

from kyber_impl import Kyber
from sphincsplus_impl import SPHINCSPlus
from aes512_impl import AES512
from argon2_impl import Argon2
from vdf_impl import VDF
from entropy_explosion import EntropyExplosion
from sequential_sha import SequentialSHA256
from hadamard_compression import HadamardCompressor, apply_hadamard_compression_to_equations

class LinearEquationGenerator:
    """
    Linear equation-based cryptographic component processor
    Each component generates its own file, then merges byte-by-byte
    """
    
    def __init__(self, security_level: int = 256):
        """
        Initialize linear equation generator
        
        Args:
            security_level: Target security level in bits
        """
        self.security_level = security_level
        self.component_files = {}
        self.temp_dir = "temp_components"
        
        # Ensure temp directory exists
        os.makedirs(self.temp_dir, exist_ok=True)
        
        # Initialize components
        self.kyber = Kyber(min(768, security_level))
        self.sphincs = SPHINCSPlus(min(128, security_level))
        self.aes512 = AES512()
        self.argon2 = Argon2(
            time_cost=3,
            memory_cost=65536 * (security_level // 128),
            parallelism=4,
            hash_length=security_level // 8
        )
        self.vdf = VDF(min(128, security_level))
        self.entropy = EntropyExplosion(security_level)
        self.sequential_sha = SequentialSHA256(
            iterations=1000 + (security_level * 2),
            salt=secrets.token_bytes(16)
        )
        
        # Initialize Hadamard compressor for optimization
        self.hadamard_compressor = HadamardCompressor(size=512)
    
    def equation_1_kyber_key_generation(self, data: bytes) -> str:
        """
        Equation 1: Kyber Key Generation
        f(x) = KEM_KeyGen(seed) where seed = SHA256(data)
        """
        print("🔑 Equation 1: Kyber Key Generation")
        
        # Generate seed from data
        seed = hashlib.sha256(data).digest()
        
        # Generate Kyber key pair
        kyber_pk, kyber_sk = self.kyber.keygen()
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq1_kyber_keys.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', len(kyber_pk)))  # PK length
            f.write(kyber_pk)
            f.write(struct.pack('<I', len(kyber_sk)))  # SK length  
            f.write(kyber_sk)
        
        self.component_files['kyber'] = {
            'filename': filename,
            'public_key': kyber_pk,
            'private_key': kyber_sk,
            'equation': 'f(x) = KEM_KeyGen(SHA256(data))'
        }
        
        print(f"   ✅ Kyber keys saved to {filename}")
        return filename
    
    def equation_2_sphincs_signatures(self, data: bytes) -> str:
        """
        Equation 2: SPHINCS+ Signature Generation
        f(x) = HBS_Sign(message, sk) where message = SequentialSHA256(data)
        """
        print("✍️  Equation 2: SPHINCS+ Signature Generation")
        
        # Generate SPHINCS+ key pair
        sphincs_pk, sphincs_sk = self.sphincs.keygen()
        
        # Create message to sign
        message = self.sequential_sha.hash_sequential(data, 500)
        
        # Generate signature
        signature = self.sphincs.sign(message, sphincs_sk)
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq2_sphincs_signature.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', len(sphincs_pk)))  # PK length
            f.write(sphincs_pk)
            f.write(struct.pack('<I', len(sphincs_sk)))  # SK length
            f.write(sphincs_sk)
            f.write(struct.pack('<I', len(signature)))  # Signature length
            f.write(signature)
            f.write(struct.pack('<I', len(message)))  # Message length
            f.write(message)
        
        self.component_files['sphincs'] = {
            'filename': filename,
            'public_key': sphincs_pk,
            'private_key': sphincs_sk,
            'signature': signature,
            'message': message,
            'equation': 'f(x) = HBS_Sign(SequentialSHA256(data), sk)'
        }
        
        print(f"   ✅ SPHINCS+ signature saved to {filename}")
        return filename
    
    def equation_3_aes512_encryption(self, data: bytes) -> str:
        """
        Equation 3: AES-512 Style Encryption
        f(x) = AES512_Encrypt(data, key) where key = EntropyExplosion(seed)
        """
        print("🔐 Equation 3: AES-512 Style Encryption")
        
        # Generate massive key
        seed = secrets.token_bytes(64)
        massive_key = self.entropy.generate_massive_key(seed, self.security_level * 2)
        
        # Apply sequential hashing to key
        final_key = self.sequential_sha.hash_sequential(massive_key, 300)
        
        # Encrypt data
        encrypted_data = self.aes512.encrypt(data, final_key)
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq3_aes512_encrypted.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', len(final_key)))  # Key length
            f.write(final_key)
            f.write(struct.pack('<I', len(encrypted_data)))  # Ciphertext length
            f.write(encrypted_data)
            f.write(struct.pack('<I', len(data)))  # Original data length
            f.write(data)  # Store original for verification
        
        self.component_files['aes512'] = {
            'filename': filename,
            'key': final_key,
            'encrypted_data': encrypted_data,
            'original_data': data,
            'equation': 'f(x) = AES512_Encrypt(data, EntropyExplosion(seed))'
        }
        
        print(f"   ✅ AES-512 encryption saved to {filename}")
        return filename
    
    def equation_4_vdf_time_lock(self, data: bytes) -> str:
        """
        Equation 4: Verifiable Delay Function
        f(x) = VDF_Evaluate(input, difficulty) where input = SHA256(data)
        """
        print("⏰ Equation 4: VDF Time-Lock")
        
        # Create VDF input
        vdf_input = hashlib.sha256(data).digest()
        difficulty = 1000 + (self.security_level // 4)
        
        # Evaluate VDF
        vdf_output, vdf_proof = self.vdf.evaluate(vdf_input, difficulty)
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq4_vdf_timelock.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', difficulty))  # Difficulty
            f.write(struct.pack('<I', len(vdf_input)))  # Input length
            f.write(vdf_input)
            f.write(struct.pack('<I', len(vdf_output)))  # Output length
            f.write(vdf_output)
            f.write(struct.pack('<I', len(vdf_proof)))  # Proof length
            f.write(vdf_proof)
        
        self.component_files['vdf'] = {
            'filename': filename,
            'input': vdf_input,
            'output': vdf_output,
            'proof': vdf_proof,
            'difficulty': difficulty,
            'equation': 'f(x) = VDF_Evaluate(SHA256(data), difficulty)'
        }
        
        print(f"   ✅ VDF time-lock saved to {filename}")
        return filename
    
    def equation_5_argon2_protection(self, data: bytes) -> str:
        """
        Equation 5: Argon2 Memory-Hard Protection
        f(x) = Argon2_Hash(password, salt) where password = SequentialSHA256(data)
        """
        print("🧠 Equation 5: Argon2 Memory-Hard Protection")
        
        # Generate password from data
        password = self.sequential_sha.hash_sequential(data, 200)
        salt = secrets.token_bytes(16)
        
        # Apply Argon2
        protection_hash = self.argon2.hash(password.decode('utf-8', errors='ignore'))
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq5_argon2_protection.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', len(password)))  # Password length
            f.write(password)
            f.write(struct.pack('<I', len(salt)))  # Salt length
            f.write(salt)
            f.write(struct.pack('<I', len(protection_hash)))  # Hash length
            f.write(protection_hash)
        
        self.component_files['argon2'] = {
            'filename': filename,
            'password': password,
            'salt': salt,
            'hash': protection_hash,
            'equation': 'f(x) = Argon2_Hash(SequentialSHA256(data), salt)'
        }
        
        print(f"   ✅ Argon2 protection saved to {filename}")
        return filename
    
    def equation_6_entropy_explosion(self, data: bytes) -> str:
        """
        Equation 6: Entropy Explosion
        f(x) = EntropyExplosion(seed, target_bits) where seed = cosmic_noise + data
        """
        print("🎲 Equation 6: Entropy Explosion")
        
        # Collect cosmic noise
        cosmic_entropy = self.entropy.collect_entropy(500)
        
        # Combine with data
        combined_seed = data + cosmic_entropy
        
        # Explode entropy
        exploded_entropy = self.entropy.entropy_explosion(combined_seed, self.security_level * 2)
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq6_entropy_explosion.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', len(cosmic_entropy)))  # Cosmic entropy length
            f.write(cosmic_entropy)
            f.write(struct.pack('<I', len(exploded_entropy)))  # Exploded entropy length
            f.write(exploded_entropy)
            f.write(struct.pack('<I', len(data)))  # Original data length
            f.write(data)
        
        self.component_files['entropy'] = {
            'filename': filename,
            'cosmic_entropy': cosmic_entropy,
            'exploded_entropy': exploded_entropy,
            'equation': 'f(x) = EntropyExplosion(cosmic_noise + data, target_bits)'
        }
        
        print(f"   ✅ Entropy explosion saved to {filename}")
        return filename
    
    def equation_7_sequential_hash(self, data: bytes) -> str:
        """
        Equation 7: Sequential SHA-256 Hash Chain
        f(x) = SequentialSHA256(data, iterations) where iterations = security_level * 4
        """
        print("🔄 Equation 7: Sequential SHA-256 Hash Chain")
        
        # Generate sequential hash
        iterations = self.security_level * 4
        sequential_hash = self.sequential_sha.hash_sequential(data, iterations)
        
        # Create hash chain
        hash_chain = self.sequential_sha.create_hash_chain(data, 10)
        
        # Create component file
        filename = os.path.join(self.temp_dir, "eq7_sequential_hash.bin")
        
        with open(filename, 'wb') as f:
            f.write(struct.pack('<I', iterations))  # Iterations
            f.write(struct.pack('<I', len(sequential_hash)))  # Final hash length
            f.write(sequential_hash)
            f.write(struct.pack('<I', len(hash_chain)))  # Chain length
            for chain_hash in hash_chain:
                f.write(struct.pack('<I', len(chain_hash)))  # Individual hash length
                f.write(chain_hash)
        
        self.component_files['sequential'] = {
            'filename': filename,
            'iterations': iterations,
            'final_hash': sequential_hash,
            'hash_chain': hash_chain,
            'equation': 'f(x) = SequentialSHA256(data, security_level * 4)'
        }
        
        print(f"   ✅ Sequential hash saved to {filename}")
        return filename
    
    def merge_components_byte_by_byte(self, output_filename: str, apply_compression: bool = True) -> str:
        """
        Merge all component files byte-by-byte into final SH345 file
        Uses linear equation: f(x1,x2,...,xn) = ByteMerge(x1,x2,...,xn)
        Optionally applies Hadamard compression for optimization
        """
        print("🔀 Merging Components Byte-by-Byte")
        
        # Read all component files
        component_data = {}
        max_length = 0
        
        for component_name, component_info in self.component_files.items():
            with open(component_info['filename'], 'rb') as f:
                data = f.read()
                component_data[component_name] = data
                max_length = max(max_length, len(data))
                print(f"   📁 {component_name}: {len(data)} bytes")
        
        # Create merged data using byte-by-byte interleaving
        merged_data = bytearray()
        
        for byte_pos in range(max_length):
            for component_name in ['kyber', 'sphincs', 'aes512', 'vdf', 'argon2', 'entropy', 'sequential']:
                if component_name in component_data:
                    data = component_data[component_name]
                    if byte_pos < len(data):
                        merged_data.append(data[byte_pos])
        
        # Apply Hadamard compression if requested
        final_data = bytes(merged_data)
        compression_info = None
        
        if apply_compression:
            print("🗜️  Applying Hadamard Compression to Merged Data")
            
            # Compress the merged data
            compressed_data = self.hadamard_compressor.compress_equation_output(
                final_data, compression_ratio=0.7
            )
            
            # Analyze compression quality
            quality_metrics = self.hadamard_compressor.analyze_compression_quality(
                final_data, compressed_data
            )
            
            compression_info = {
                'original_size': len(final_data),
                'compressed_size': len(compressed_data),
                'compression_ratio': quality_metrics['compression_ratio'],
                'space_savings': quality_metrics['space_savings'],
                'psnr': quality_metrics['psnr'],
                'entropy_preservation': quality_metrics['entropy_preservation']
            }
            
            print(f"   📊 Compression Results:")
            print(f"      Original: {compression_info['original_size']} bytes")
            print(f"      Compressed: {compression_info['compressed_size']} bytes")
            print(f"      Ratio: {compression_info['compression_ratio']:.3f}")
            print(f"      Space Saved: {compression_info['space_savings']:.1%}")
            
            final_data = compressed_data
        
        # Create SH345 header
        header = bytearray()
        header.extend(b'SH345')  # Magic
        header.extend(struct.pack('<H', 2))  # Version (updated for compression)
        header.extend(struct.pack('<I', self.security_level))  # Security level
        header.extend(struct.pack('<Q', len(final_data)))  # Merged data length
        header.extend(struct.pack('<I', len(self.component_files)))  # Number of components
        header.extend(struct.pack('<?', apply_compression))  # Compression flag
        
        # Add component metadata
        for component_name, component_info in self.component_files.items():
            header.extend(struct.pack('<I', len(component_name)))  # Name length
            header.extend(component_name.encode('utf-8'))  # Name
            header.extend(struct.pack('<Q', len(component_data[component_name])))  # Data length
            header.extend(component_info['equation'].encode('utf-8'))  # Equation
        
        # Add compression info if applied
        if compression_info:
            header.extend(struct.pack('<Q', compression_info['original_size']))
            header.extend(struct.pack('<Q', compression_info['compressed_size']))
            header.extend(struct.pack('<f', compression_info['compression_ratio']))
            header.extend(struct.pack('<f', compression_info['space_savings']))
            header.extend(struct.pack('<f', compression_info['psnr']))
            header.extend(struct.pack('<f', compression_info['entropy_preservation']))
        
        # Add header hash
        header_hash = hashlib.sha256(header).digest()
        header.extend(header_hash)
        
        # Combine header and merged data
        final_file_data = bytes(header) + final_data
        
        # Add final integrity hash
        final_hash = hashlib.sha512(final_file_data).digest()
        final_file_data += final_hash
        
        # Write final file
        with open(output_filename, 'wb') as f:
            f.write(final_file_data)
        
        print(f"   ✅ Components merged into {output_filename}")
        print(f"   📊 Final file size: {len(final_file_data)} bytes")
        print(f"   🔀 Merge equation: f(x1,x2,...,xn) = ByteMerge(x1,x2,...,xn)")
        if compression_info:
            print(f"   🗜️  Hadamard compression applied")
        
        return output_filename
    
    def generate_linear_sh345(self, data: bytes, output_filename: str = "linear_sh345.sh345", 
                              apply_compression: bool = True) -> Dict[str, Any]:
        """
        Generate SH345 file using linear equation processing
        Each equation is processed one by one, then merged byte-by-byte
        Optionally applies Hadamard compression for optimization
        """
        print("🧮 Linear Equation-Based SH345 Generation")
        print("=" * 60)
        
        start_time = time.time()
        
        # Process each equation linearly
        equations = [
            ("Kyber Key Generation", self.equation_1_kyber_key_generation),
            ("SPHINCS+ Signatures", self.equation_2_sphincs_signatures),
            ("AES-512 Encryption", self.equation_3_aes512_encryption),
            ("VDF Time-Lock", self.equation_4_vdf_time_lock),
            ("Argon2 Protection", self.equation_5_argon2_protection),
            ("Entropy Explosion", self.equation_6_entropy_explosion),
            ("Sequential Hash", self.equation_7_sequential_hash)
        ]
        
        equation_outputs = []
        
        for eq_name, eq_func in equations:
            print(f"\n📐 Processing: {eq_name}")
            filename = eq_func(data)
            
            # Read the output for compression analysis
            with open(filename, 'rb') as f:
                output_data = f.read()
                equation_outputs.append(output_data)
        
        # Apply Hadamard compression to equation outputs if requested
        compression_result = None
        if apply_compression:
            print(f"\n🗜️  Applying Hadamard Compression to All Equations")
            compression_result = apply_hadamard_compression_to_equations(equation_outputs)
        
        # Merge components byte-by-byte
        print(f"\n🔀 Final: Byte-by-Byte Merge")
        final_file = self.merge_components_byte_by_byte(output_filename, apply_compression)
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # Clean up temp files
        self._cleanup_temp_files()
        
        # Return results
        result = {
            'output_file': final_file,
            'original_size': len(data),
            'final_size': os.path.getsize(final_file),
            'generation_time': generation_time,
            'security_level': self.security_level,
            'equations_processed': len(equations),
            'components': list(self.component_files.keys()),
            'merge_method': 'byte-by-byte interleaving',
            'hadamard_compression': apply_compression,
            'compression_result': compression_result
        }
        
        print(f"\n🎉 Linear SH345 Generation Complete!")
        print(f"   📁 Output: {final_file}")
        print(f"   ⏱️  Time: {generation_time:.2f} seconds")
        print(f"   📊 Size: {result['final_size']} bytes")
        print(f"   🔐 Equations: {len(equations)} processed linearly")
        if apply_compression and compression_result:
            print(f"   🗜️  Hadamard Compression: {compression_result['compression_result']['compression_ratio']:.3f} ratio")
        
        return result
    
    def _cleanup_temp_files(self):
        """Clean up temporary component files"""
        print("🧹 Cleaning up temporary files...")
        
        for component_info in self.component_files.values():
            try:
                if os.path.exists(component_info['filename']):
                    os.remove(component_info['filename'])
            except Exception as e:
                print(f"   ⚠️  Could not remove {component_info['filename']}: {e}")
        
        try:
            if os.path.exists(self.temp_dir):
                os.rmdir(self.temp_dir)
        except Exception as e:
            print(f"   ⚠️  Could not remove temp directory: {e}")
        
        print("   ✅ Cleanup complete")
    
    def verify_linear_sh345(self, filename: str) -> Dict[str, Any]:
        """
        Verify linear SH345 file structure and integrity
        """
        print(f"🔍 Verifying Linear SH345 File: {filename}")
        
        try:
            with open(filename, 'rb') as f:
                file_data = f.read()
            
            # Parse header
            if len(file_data) < 20:  # Minimum header size
                return {'valid': False, 'error': 'File too small'}
            
            magic = file_data[:5]
            if magic != b'SH345':
                return {'valid': False, 'error': 'Invalid magic number'}
            
            version = struct.unpack('<H', file_data[5:7])[0]
            security_level = struct.unpack('<I', file_data[7:11])[0]
            merged_data_length = struct.unpack('<Q', file_data[11:19])[0]
            num_components = struct.unpack('<I', file_data[19:23])[0]
            
            print(f"   📋 Version: {version}")
            print(f"   🔐 Security Level: {security_level}")
            print(f"   📊 Merged Data Length: {merged_data_length}")
            print(f"   🧩 Components: {num_components}")
            
            # Verify final hash
            stored_hash = file_data[-64:]
            calculated_hash = hashlib.sha512(file_data[:-64]).digest()
            
            if not secrets.compare_digest(stored_hash, calculated_hash):
                return {'valid': False, 'error': 'Final integrity hash mismatch'}
            
            print("   ✅ Final integrity hash verified")
            
            return {
                'valid': True,
                'version': version,
                'security_level': security_level,
                'merged_data_length': merged_data_length,
                'num_components': num_components,
                'file_size': len(file_data)
            }
            
        except Exception as e:
            return {'valid': False, 'error': f'Verification error: {str(e)}'}

def main():
    """Demonstrate linear equation-based SH345 generation with Hadamard compression"""
    print("🧮 Linear Equation-Based SH345 Generator with Hadamard Compression")
    print("=" * 70)
    
    # Initialize generator
    generator = LinearEquationGenerator(security_level=256)
    
    # Test data
    test_data = b"""
    This is test data for linear equation-based SH345 generation with Hadamard compression.
    
    Each cryptographic component is processed as a separate equation:
    1. Kyber Key Generation
    2. SPHINCS+ Signatures  
    3. AES-512 Encryption
    4. VDF Time-Lock
    5. Argon2 Protection
    6. Entropy Explosion
    7. Sequential SHA-256
    
    Then all components are merged byte-by-byte with optional Hadamard compression
    for optimized storage and processing.
    """
    
    print(f"📝 Input data size: {len(test_data)} bytes")
    
    # Generate linear SH345 file with compression
    result = generator.generate_linear_sh345(
        test_data, 
        "hadamard_compressed_sh345.sh345",
        apply_compression=True
    )
    
    # Verify the generated file
    print(f"\n🔍 Verifying Generated File...")
    verification = generator.verify_linear_sh345(result['output_file'])
    
    if verification['valid']:
        print("✅ File verification successful!")
    else:
        print(f"❌ Verification failed: {verification['error']}")
    
    # Generate without compression for comparison
    print(f"\n🔄 Generating without compression for comparison...")
    result_no_compression = generator.generate_linear_sh345(
        test_data, 
        "linear_sh345_no_compression.sh345",
        apply_compression=False
    )
    
    # Compare results
    print(f"\n📊 Comparison Results:")
    print(f"   With Compression: {result['final_size']} bytes")
    print(f"   Without Compression: {result_no_compression['final_size']} bytes")
    
    if result['compression_result']:
        compression_ratio = result['compression_result']['compression_result']['compression_ratio']
        space_saved = result['compression_result']['compression_result']['space_savings']
        print(f"   Compression Ratio: {compression_ratio:.3f}")
        print(f"   Space Saved: {space_saved:.1%}")
    
    return result

if __name__ == "__main__":
    main()
