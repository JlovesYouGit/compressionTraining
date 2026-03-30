"""
SH345 File Format Generator
Combines all cryptographic components into a single secure file format
"""

import hashlib
import secrets
import struct
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, Tuple

from kyber_impl import Kyber
from sphincsplus_impl import SPHINCSPlus
from aes512_impl import AES512
from argon2_impl import Argon2
from vdf_impl import VDF
from entropy_explosion import EntropyExplosion
from sequential_sha import SequentialSHA256

class SH345Generator:
    """
    SH345 - Secure Hybrid 345 Cryptographic File Format
    Combines multiple quantum-resistant cryptographic primitives
    """
    
    MAGIC = b'SH345'
    VERSION = 1
    
    def __init__(self, security_level: int = 512):
        """
        Initialize SH345 generator
        
        Args:
            security_level: Target security level in bits (128, 192, 256, 512)
        """
        self.security_level = security_level
        
        # Generate master keys first
        self._generate_master_keys()
        
        # Initialize cryptographic components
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
        
        # Initialize sequential SHA-256 for precise generation
        self.sequential_sha = SequentialSHA256(
            iterations=1000 + (security_level * 2),
            salt=self._derive_key(b'sequential_sha_salt', 16)
        )
    
    def _generate_master_keys(self):
        """Generate master keys for all components"""
        print("Generating master keys...")
        
        # Generate entropy-exploded master seed
        master_seed = secrets.token_bytes(64)
        
        # Initialize entropy with a temporary seed for master key generation
        temp_entropy = EntropyExplosion(self.security_level)
        self.master_entropy = temp_entropy.generate_massive_key(master_seed, 1024)
        
        # Derive component keys
        self.kyber_key = self._derive_key(b'kyber', 64)
        self.sphincs_key = self._derive_key(b'sphincs', 128)
        self.aes_key = self._derive_key(b'aes512', 64)
        self.argon2_salt = self._derive_key(b'argon2_salt', 16)
        self.vdf_seed = self._derive_key(b'vdf', 32)
        
        print("Master keys generated")
    
    def _derive_key(self, purpose: bytes, length: int) -> bytes:
        """Derive key from master entropy"""
        return hashlib.shake_256(self.master_entropy + purpose).digest(length)
    
    def generate_sh345_file(self, data: bytes, filename: str, 
                           vdf_difficulty: int = 10000) -> Dict[str, Any]:
        """
        Generate SH345 file with all cryptographic components
        
        Args:
            data: Data to encrypt and protect
            filename: Output filename
            vdf_difficulty: VDF difficulty for time-lock
            
        Returns:
            Dictionary with file information
        """
        print(f"Generating SH345 file: {filename}")
        start_time = time.time()
        
        # Step 0: Apply sequential SHA-256 for precise generation
        print("0. Applying sequential SHA-256 for precise generation...")
        data_hash = self.sequential_sha.hash_sequential(data)
        precise_data = data + data_hash  # Append hash for integrity
        
        # Step 1: Generate key pair for asymmetric encryption
        print("1. Generating Kyber key pair...")
        kyber_pk, kyber_sk = self.kyber.keygen()
        
        # Step 2: Generate key pair for signatures
        print("2. Generating SPHINCS+ key pair...")
        sphincs_pk, sphincs_sk = self.sphincs.keygen()
        
        # Step 3: Generate massive symmetric key with sequential hashing
        print("3. Generating massive symmetric key with sequential hashing...")
        base_key = self.entropy.generate_massive_key(
            self.aes_key, 
            self.security_level * 2  # Double security for symmetric
        )
        massive_sym_key = self.sequential_sha.hash_sequential(base_key, 500)
        
        # Step 4: Encrypt data with AES-512
        print("4. Encrypting data with AES-512...")
        encrypted_data = self.aes512.encrypt(precise_data, massive_sym_key)
        
        # Step 5: Apply VDF for time-lock
        print(f"5. Applying VDF time-lock (difficulty: {vdf_difficulty})...")
        vdf_input = massive_sym_key + encrypted_data[:64]  # Use part of ciphertext
        vdf_output, vdf_proof = self.vdf.evaluate(vdf_input, vdf_difficulty)
        
        # Step 6: Encrypt symmetric key with Kyber
        print("6. Encrypting symmetric key with Kyber...")
        encrypted_sym_key, kyber_shared_secret = self.kyber.encapsulate(kyber_pk)
        
        # Step 7: Sign everything with SPHINCS+
        print("7. Signing with SPHINCS+...")
        signature_data = (
            kyber_pk + sphincs_pk + encrypted_data + 
            vdf_output + vdf_proof + encrypted_sym_key + data_hash
        )
        signature = self.sphincs.sign(signature_data, sphincs_sk)
        
        # Step 8: Apply Argon2 to protect against brute force
        print("8. Applying Argon2 memory-hard protection...")
        protection_hash = self.argon2.hash(str(signature_data))
        
        # Step 9: Create final sequential hash for file integrity
        print("9. Creating final sequential hash for file integrity...")
        final_integrity_hash = self.sequential_sha.hash_sequential(
            signature_data + protection_hash, 2000
        )
        
        # Step 10: Create SH345 file structure
        print("10. Creating SH345 file structure...")
        sh345_data = self._create_sh345_structure(
            kyber_pk=kyber_pk,
            sphincs_pk=sphincs_pk,
            encrypted_data=encrypted_data,
            encrypted_sym_key=encrypted_sym_key,
            vdf_output=vdf_output,
            vdf_proof=vdf_proof,
            signature=signature,
            protection_hash=protection_hash,
            data_hash=data_hash,
            final_integrity_hash=final_integrity_hash,
            metadata={
                'security_level': self.security_level,
                'vdf_difficulty': vdf_difficulty,
                'creation_time': datetime.utcnow().isoformat(),
                'data_size': len(data),
                'encrypted_size': len(encrypted_data),
                'sequential_sha_iterations': self.sequential_sha.iterations
            }
        )
        
        # Step 10: Write file
        print(f"10. Writing SH345 file: {filename}")
        with open(filename, 'wb') as f:
            f.write(sh345_data)
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # Return file information
        file_info = {
            'filename': filename,
            'original_size': len(data),
            'file_size': len(sh345_data),
            'security_level': self.security_level,
            'vdf_difficulty': vdf_difficulty,
            'generation_time_seconds': generation_time,
            'components': {
                'kyber_security': min(768, self.security_level),
                'sphincs_security': min(128, self.security_level),
                'aes_security': self.security_level * 2,
                'argon2_memory_kb': self.argon2.memory_cost,
                'vdf_security': min(128, self.security_level)
            }
        }
        
        print(f"SH345 file generated successfully in {generation_time:.2f} seconds")
        return file_info
    
    def _create_sh345_structure(self, **kwargs) -> bytes:
        """Create SH345 file structure"""
        # Create metadata JSON
        metadata = kwargs.get('metadata', {})
        metadata_json = json.dumps(metadata, separators=(',', ':')).encode('utf-8')
        
        # Calculate component sizes
        kyber_pk_size = len(kwargs['kyber_pk'])
        sphincs_pk_size = len(kwargs['sphincs_pk'])
        encrypted_data_size = len(kwargs['encrypted_data'])
        encrypted_sym_key_size = len(kwargs['encrypted_sym_key'])
        vdf_output_size = len(kwargs['vdf_output'])
        vdf_proof_size = len(kwargs['vdf_proof'])
        signature_size = len(kwargs['signature'])
        protection_hash_size = len(kwargs['protection_hash'])
        data_hash_size = len(kwargs['data_hash'])
        final_integrity_hash_size = len(kwargs['final_integrity_hash'])
        metadata_size = len(metadata_json)
        
        # Create header
        header = bytearray()
        header.extend(self.MAGIC)  # 4 bytes
        header.extend(struct.pack('<H', self.VERSION))  # 2 bytes
        header.extend(struct.pack('<I', self.security_level))  # 4 bytes
        
        # Component sizes (all 8 bytes each) - updated for new components
        header.extend(struct.pack('<Q', kyber_pk_size))
        header.extend(struct.pack('<Q', sphincs_pk_size))
        header.extend(struct.pack('<Q', encrypted_data_size))
        header.extend(struct.pack('<Q', encrypted_sym_key_size))
        header.extend(struct.pack('<Q', vdf_output_size))
        header.extend(struct.pack('<Q', vdf_proof_size))
        header.extend(struct.pack('<Q', signature_size))
        header.extend(struct.pack('<Q', protection_hash_size))
        header.extend(struct.pack('<Q', data_hash_size))
        header.extend(struct.pack('<Q', final_integrity_hash_size))
        header.extend(struct.pack('<Q', metadata_size))
        
        # Add integrity hash of header
        header_hash = hashlib.sha256(header).digest()
        header.extend(header_hash)
        
        # Assemble file
        file_data = bytearray()
        file_data.extend(header)
        file_data.extend(kwargs['kyber_pk'])
        file_data.extend(kwargs['sphincs_pk'])
        file_data.extend(kwargs['encrypted_data'])
        file_data.extend(kwargs['encrypted_sym_key'])
        file_data.extend(kwargs['vdf_output'])
        file_data.extend(kwargs['vdf_proof'])
        file_data.extend(kwargs['signature'])
        file_data.extend(kwargs['protection_hash'])
        file_data.extend(kwargs['data_hash'])
        file_data.extend(kwargs['final_integrity_hash'])
        file_data.extend(metadata_json)
        
        # Add final file integrity hash
        file_hash = hashlib.sha512(file_data).digest()
        file_data.extend(file_hash)
        
        return bytes(file_data)
    
    def verify_sh345_file(self, filename: str) -> Dict[str, Any]:
        """
        Verify SH345 file integrity and authenticity
        
        Args:
            filename: SH345 file to verify
            
        Returns:
            Verification result
        """
        print(f"Verifying SH345 file: {filename}")
        
        try:
            with open(filename, 'rb') as f:
                file_data = f.read()
            
            # Parse header
            if len(file_data) < len(self.MAGIC) + 2 + 4:
                return {'valid': False, 'error': 'File too small'}
            
            magic = file_data[:4]
            if magic != self.MAGIC:
                return {'valid': False, 'error': 'Invalid magic number'}
            
            version = struct.unpack('<H', file_data[4:6])[0]
            if version != self.VERSION:
                return {'valid': False, 'error': f'Unsupported version: {version}'}
            
            security_level = struct.unpack('<I', file_data[6:10])[0]
            
            # Parse component sizes (updated for new components)
            offset = 10
            sizes = {}
            component_names = [
                'kyber_pk', 'sphincs_pk', 'encrypted_data', 'encrypted_sym_key',
                'vdf_output', 'vdf_proof', 'signature', 'protection_hash',
                'data_hash', 'final_integrity_hash', 'metadata'
            ]
            
            for name in component_names:
                sizes[name] = struct.unpack('<Q', file_data[offset:offset+8])[0]
                offset += 8
            
            # Verify header hash
            header_data = file_data[:offset]
            stored_header_hash = file_data[offset:offset+32]
            calculated_header_hash = hashlib.sha256(header_data).digest()
            
            if stored_header_hash != calculated_header_hash:
                return {'valid': False, 'error': 'Header integrity check failed'}
            
            offset += 32
            
            # Extract components
            components = {}
            for name in component_names:
                components[name] = file_data[offset:offset+sizes[name]]
                offset += sizes[name]
            
            # Parse metadata
            try:
                metadata = json.loads(components['metadata'].decode('utf-8'))
            except:
                return {'valid': False, 'error': 'Invalid metadata JSON'}
            
            # Verify final file hash
            stored_file_hash = file_data[-64:]
            calculated_file_hash = hashlib.sha512(file_data[:-64]).digest()
            
            if stored_file_hash != calculated_file_hash:
                return {'valid': False, 'error': 'File integrity check failed'}
            
            # Verify VDF
            vdf_input = components['encrypted_sym_key'] + components['encrypted_data'][:64]
            vdf_valid = self.vdf.verify(vdf_input, components['vdf_output'], components['vdf_proof'])
            
            if not vdf_valid:
                return {'valid': False, 'error': 'VDF verification failed'}
            
            # Verify SPHINCS+ signature
            signature_data = (
                components['kyber_pk'] + components['sphincs_pk'] + 
                components['encrypted_data'] + components['vdf_output'] + 
                components['vdf_proof'] + components['encrypted_sym_key'] + 
                components['data_hash']
            )
            
            signature_valid = self.sphincs.verify(
                signature_data, 
                components['signature'], 
                components['sphincs_pk']
            )
            
            if not signature_valid:
                return {'valid': False, 'error': 'Signature verification failed'}
            
            # Verify Argon2 protection
            protection_valid = self.argon2.verify(str(signature_data), components['protection_hash'])
            
            if not protection_valid:
                return {'valid': False, 'error': 'Argon2 protection verification failed'}
            
            # Verify sequential SHA-256 integrity hash
            expected_final_hash = self.sequential_sha.hash_sequential(
                signature_data + components['protection_hash'], 2000
            )
            
            if not secrets.compare_digest(expected_final_hash, components['final_integrity_hash']):
                return {'valid': False, 'error': 'Sequential SHA-256 integrity check failed'}
            
            return {
                'valid': True,
                'security_level': security_level,
                'metadata': metadata,
                'components_verified': {
                    'header_integrity': True,
                    'file_integrity': True,
                    'vdf': vdf_valid,
                    'signature': signature_valid,
                    'argon2_protection': protection_valid,
                    'sequential_sha_integrity': True
                }
            }
            
        except Exception as e:
            return {'valid': False, 'error': f'Verification error: {str(e)}'}
    
    def decrypt_sh345_file(self, filename: str, kyber_private_key: bytes, 
                          sphincs_private_key: bytes) -> bytes:
        """
        Decrypt SH345 file (requires private keys)
        
        Args:
            filename: SH345 file to decrypt
            kyber_private_key: Kyber private key
            sphincs_private_key: SPHINCS+ private key
            
        Returns:
            Decrypted data
        """
        print(f"Decrypting SH345 file: {filename}")
        
        # First verify the file
        verification = self.verify_sh345_file(filename)
        if not verification['valid']:
            raise ValueError(f"File verification failed: {verification['error']}")
        
        # Read and parse file
        with open(filename, 'rb') as f:
            file_data = f.read()
        
        # Parse components (same as verification)
        offset = 10  # Skip magic, version, security level
        component_names = [
            'kyber_pk', 'sphincs_pk', 'encrypted_data', 'encrypted_sym_key',
            'vdf_output', 'vdf_proof', 'signature', 'protection_hash',
            'data_hash', 'final_integrity_hash', 'metadata'
        ]
        
        for _ in component_names:
            offset += 8  # Skip size fields
        
        offset += 32  # Skip header hash
        
        components = {}
        for name in component_names:
            size = struct.unpack('<Q', file_data[offset-8:offset])[0]
            components[name] = file_data[offset:offset+size]
            offset += size
        
        # Decrypt symmetric key with Kyber
        shared_secret = self.kyber.decapsulate(components['encrypted_sym_key'], kyber_private_key)
        
        # Derive AES key from shared secret
        aes_key = hashlib.shake_256(shared_secret + b'aes_derivation').digest(64)
        
        # Decrypt data with AES-512
        decrypted_data = self.aes512.decrypt(components['encrypted_data'], aes_key)
        
        # Verify and extract original data using sequential SHA-256
        original_data = decrypted_data[:-32]  # Remove appended hash
        stored_hash = decrypted_data[-32:]  # Extract stored hash
        
        # Verify the sequential SHA-256 hash
        computed_hash = self.sequential_sha.hash_sequential(original_data)
        if not secrets.compare_digest(computed_hash, stored_hash):
            raise ValueError("Sequential SHA-256 integrity verification failed during decryption")
        
        print("SH345 file decrypted successfully with sequential SHA-256 verification")
        return original_data
    
    def get_file_info(self, filename: str) -> Dict[str, Any]:
        """Get information about SH345 file without decrypting"""
        try:
            with open(filename, 'rb') as f:
                file_data = f.read()
            
            # Parse basic header info
            magic = file_data[:4]
            if magic != self.MAGIC:
                return {'error': 'Not a valid SH345 file'}
            
            version = struct.unpack('<H', file_data[4:6])[0]
            security_level = struct.unpack('<I', file_data[6:10])[0]
            
            # Parse component sizes (updated for new components)
            offset = 10
            sizes = {}
            component_names = [
                'kyber_pk', 'sphincs_pk', 'encrypted_data', 'encrypted_sym_key',
                'vdf_output', 'vdf_proof', 'signature', 'protection_hash',
                'data_hash', 'final_integrity_hash', 'metadata'
            ]
            
            for name in component_names:
                sizes[name] = struct.unpack('<Q', file_data[offset:offset+8])[0]
                offset += 8
            
            # Parse metadata
            offset += 32  # Skip header hash
            for name in component_names:
                offset += sizes[name]
            
            try:
                metadata = json.loads(file_data[offset:offset+sizes['metadata']].decode('utf-8'))
            except:
                metadata = {}
            
            return {
                'valid': True,
                'version': version,
                'security_level': security_level,
                'file_size': len(file_data),
                'component_sizes': sizes,
                'metadata': metadata,
                'sequential_sha_iterations': metadata.get('sequential_sha_iterations', 'Unknown')
            }
            
        except Exception as e:
            return {'error': f'Error reading file: {str(e)}'}
    
    def benchmark_generation(self, data_size: int = 1024) -> Dict[str, Any]:
        """Benchmark SH345 file generation"""
        test_data = secrets.token_bytes(data_size)
        test_filename = f"benchmark_sh345_{int(time.time())}.sh345"
        
        start_time = time.time()
        file_info = self.generate_sh345_file(test_data, test_filename, vdf_difficulty=1000)
        total_time = time.time() - start_time
        
        # Clean up
        import os
        try:
            os.remove(test_filename)
        except:
            pass
        
        return {
            'data_size_bytes': data_size,
            'total_time_seconds': total_time,
            'throughput_mbps': (data_size / (1024*1024)) / total_time,
            'file_info': file_info
        }
