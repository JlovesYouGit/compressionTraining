"""
Sequential SHA-256 Hashing Implementation
Provides precise, deterministic hash generation with configurable iterations
"""

import hashlib
import secrets
import struct
import time
from typing import Optional, Tuple, Dict, Any

class SequentialSHA256:
    """
    Sequential SHA-256 hasher for precise cryptographic generation
    Supports configurable iterations and deterministic output
    """
    
    def __init__(self, iterations: int = 1000, salt: Optional[bytes] = None):
        """
        Initialize sequential SHA-256 hasher
        
        Args:
            iterations: Number of SHA-256 iterations to apply
            salt: Optional salt for additional entropy
        """
        self.iterations = iterations
        self.salt = salt or secrets.token_bytes(32)
        self.hash_size = 32  # SHA-256 output size
    
    def hash_sequential(self, data: bytes, iterations: Optional[int] = None) -> bytes:
        """
        Apply sequential SHA-256 hashing
        
        Args:
            data: Input data to hash
            iterations: Number of iterations (uses default if None)
            
        Returns:
            Final hash after sequential iterations
        """
        if iterations is None:
            iterations = self.iterations
        
        current_hash = data
        
        # Apply sequential hashing
        for i in range(iterations):
            # Include iteration counter and salt for uniqueness
            hash_input = current_hash + struct.pack('<I', i) + self.salt
            current_hash = hashlib.sha256(hash_input).digest()
            
            # Optional: Add some mixing every 100 iterations
            if i > 0 and i % 100 == 0:
                current_hash = self._mix_hash(current_hash, i)
        
        return current_hash
    
    def _mix_hash(self, hash_data: bytes, iteration: int) -> bytes:
        """
        Mix hash data to prevent patterns in sequential hashing
        """
        # Apply SHA-256 with reversed data
        reversed_hash = hash_data[::-1]
        mixed = hashlib.sha256(reversed_hash + struct.pack('<I', iteration)).digest()
        
        # XOR with original
        mixed_result = bytearray()
        for i in range(len(hash_data)):
            mixed_result.append(hash_data[i] ^ mixed[i])
        
        return bytes(mixed_result)
    
    def generate_deterministic_key(self, seed: bytes, key_size: int = 32) -> bytes:
        """
        Generate deterministic key of specified size
        
        Args:
            seed: Seed value for key generation
            key_size: Desired key size in bytes
            
        Returns:
            Deterministic key of specified size
        """
        result = bytearray()
        current_hash = seed
        
        # Generate enough hash blocks for desired key size
        while len(result) < key_size:
            current_hash = self.hash_sequential(current_hash, self.iterations)
            result.extend(current_hash)
        
        return bytes(result[:key_size])
    
    def hash_with_progress(self, data: bytes, progress_callback=None) -> bytes:
        """
        Hash with progress reporting
        
        Args:
            data: Input data to hash
            progress_callback: Optional callback for progress updates
            
        Returns:
            Final hash
        """
        current_hash = data
        
        for i in range(self.iterations):
            hash_input = current_hash + struct.pack('<I', i) + self.salt
            current_hash = hashlib.sha256(hash_input).digest()
            
            if i > 0 and i % 100 == 0:
                current_hash = self._mix_hash(current_hash, i)
            
            # Report progress
            if progress_callback and i % (self.iterations // 10) == 0:
                progress = (i / self.iterations) * 100
                progress_callback(progress)
        
        return current_hash
    
    def verify_hash_chain(self, data: bytes, final_hash: bytes, 
                        iterations: Optional[int] = None) -> bool:
        """
        Verify a hash chain produces the expected final hash
        
        Args:
            data: Original input data
            final_hash: Expected final hash
            iterations: Number of iterations used
            
        Returns:
            True if verification succeeds
        """
        computed_hash = self.hash_sequential(data, iterations)
        return secrets.compare_digest(computed_hash, final_hash)
    
    def create_hash_chain(self, start_data: bytes, chain_length: int) -> list[bytes]:
        """
        Create a chain of hashes where each hash depends on the previous
        
        Args:
            start_data: Starting data
            chain_length: Number of hashes in chain
            
        Returns:
            List of hashes in the chain
        """
        chain = []
        current_hash = start_data
        
        for i in range(chain_length):
            current_hash = self.hash_sequential(current_hash, self.iterations)
            chain.append(current_hash)
        
        return chain
    
    def benchmark_performance(self, data_size: int = 1024) -> Dict[str, Any]:
        """
        Benchmark sequential hashing performance
        
        Args:
            data_size: Size of test data in bytes
            
        Returns:
            Performance metrics
        """
        test_data = secrets.token_bytes(data_size)
        
        # Test different iteration counts
        iteration_counts = [100, 500, 1000, 5000, 10000]
        results = {}
        
        for iterations in iteration_counts:
            start_time = time.time()
            hash_result = self.hash_sequential(test_data, iterations)
            end_time = time.time()
            
            elapsed = end_time - start_time
            throughput = (data_size / (1024*1024)) / elapsed if elapsed > 0 else 0
            
            results[iterations] = {
                'time_seconds': elapsed,
                'throughput_mbps': throughput,
                'hashes_per_second': iterations / elapsed if elapsed > 0 else 0,
                'result_hash': hash_result.hex()[:16] + '...'  # First 16 chars
            }
        
        return results
    
    def analyze_entropy(self, data: bytes) -> Dict[str, Any]:
        """
        Analyze entropy of sequential hashing process
        
        Args:
            data: Input data to analyze
            
        Returns:
            Entropy analysis results
        """
        original_entropy = self._calculate_entropy(data)
        
        # Collect hashes at different stages
        stage_hashes = []
        current_hash = data
        
        for i in range(0, self.iterations, max(1, self.iterations // 10)):
            current_hash = self.hash_sequential(current_hash, min(i, self.iterations - i))
            stage_hashes.append(current_hash)
        
        # Calculate entropy at each stage
        entropies = []
        for stage_hash in stage_hashes:
            entropy = self._calculate_entropy(stage_hash)
            entropies.append(entropy)
        
        return {
            'original_entropy': original_entropy,
            'final_entropy': entropies[-1] if entropies else 0,
            'entropy_progression': entropies,
            'entropy_improvement': (entropies[-1] - original_entropy) if entropies else 0
        }
    
    def _calculate_entropy(self, data: bytes) -> float:
        """Calculate Shannon entropy of data"""
        if not data:
            return 0.0
        
        # Count byte frequencies
        freq = {}
        for byte in data:
            freq[byte] = freq.get(byte, 0) + 1
        
        # Calculate entropy
        entropy = 0.0
        data_len = len(data)
        for count in freq.values():
            p = count / data_len
            if p > 0:
                import math
                entropy -= p * math.log2(p)
        
        return min(8.0, entropy)  # Cap at 8 bits per byte
    
    def create_proof_of_work(self, challenge: bytes, difficulty: int) -> Tuple[bytes, int]:
        """
        Create proof-of-work using sequential SHA-256
        
        Args:
            challenge: Challenge data
            difficulty: Target difficulty (leading zeros)
            
        Returns:
            (solution_hash, nonce) tuple
        """
        target = bytes([0] * (difficulty // 8)) + bytes([255] * (32 - difficulty // 8))
        
        for nonce in range(2**32):
            # Combine challenge with nonce
            pow_input = challenge + struct.pack('<I', nonce)
            result = self.hash_sequential(pow_input, min(100, self.iterations))
            
            if result < target:
                return result, nonce
        
        raise ValueError("Proof-of-work failed - nonce space exhausted")
    
    def verify_proof_of_work(self, challenge: bytes, solution: bytes, 
                           nonce: int, difficulty: int) -> bool:
        """
        Verify proof-of-work solution
        
        Args:
            challenge: Original challenge
            solution: Proposed solution hash
            nonce: Nonce used
            difficulty: Target difficulty
            
        Returns:
            True if solution is valid
        """
        target = bytes([0] * (difficulty // 8)) + bytes([255] * (32 - difficulty // 8))
        
        # Recompute hash
        pow_input = challenge + struct.pack('<I', nonce)
        computed = self.hash_sequential(pow_input, min(100, self.iterations))
        
        # Check if solution matches and meets difficulty
        return secrets.compare_digest(computed, solution) and solution < target
    
    def generate_file_hash(self, filename: str, chunk_size: int = 8192) -> bytes:
        """
        Generate hash for entire file using sequential processing
        
        Args:
            filename: Path to file
            chunk_size: Size of chunks to process
            
        Returns:
            Final file hash
        """
        current_hash = b''
        
        with open(filename, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                
                # Update hash with chunk
                hash_input = current_hash + chunk
                current_hash = self.hash_sequential(hash_input, 10)  # Light hashing per chunk
        
        # Final full sequential hash
        return self.hash_sequential(current_hash, self.iterations)
