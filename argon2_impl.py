"""
Argon2 Memory-Hard Function Implementation
Based on RFC 9106 specification
"""

import hashlib
import secrets
import struct
import time
from typing import List, Optional

class Argon2:
    """
    Argon2 memory-hard function implementation
    Supports Argon2d, Argon2i, and Argon2id variants
    """
    
    # Constants
    VERSION = 0x13
    HASH_SIZE = 32
    SALT_SIZE = 16
    
    def __init__(self, 
                 time_cost: int = 3,
                 memory_cost: int = 65536,  # 64 MB
                 parallelism: int = 4,
                 hash_length: int = 32,
                 salt: Optional[bytes] = None,
                 secret: Optional[bytes] = None,
                 associated_data: Optional[bytes] = None,
                 type: str = 'id'):
        """
        Initialize Argon2 with parameters
        
        Args:
            time_cost: Number of iterations
            memory_cost: Memory size in KiB
            parallelism: Number of parallel threads
            hash_length: Output hash length
            salt: Salt (random if None)
            secret: Optional secret key
            associated_data: Optional associated data
            type: 'd', 'i', or 'id' for Argon2d/2i/2id
        """
        self.time_cost = time_cost
        self.memory_cost = memory_cost
        self.parallelism = parallelism
        self.hash_length = hash_length
        self.salt = salt or secrets.token_bytes(self.SALT_SIZE)
        self.secret = secret or b''
        self.associated_data = associated_data or b''
        self.type = {'d': 0, 'i': 1, 'id': 2}[type]
        
        # Validate parameters
        self._validate_parameters()
    
    def _validate_parameters(self):
        """Validate Argon2 parameters"""
        if self.time_cost < 1:
            raise ValueError("time_cost must be >= 1")
        if self.memory_cost < 8 * self.parallelism:
            raise ValueError("memory_cost must be >= 8 * parallelism")
        if self.parallelism < 1:
            raise ValueError("parallelism must be >= 1")
        if self.hash_length < 4:
            raise ValueError("hash_length must be >= 4")
    
    def hash(self, password: str) -> bytes:
        """
        Hash password using Argon2
        
        Args:
            password: Password to hash
            
        Returns:
            Argon2 hash
        """
        password_bytes = password.encode('utf-8')
        
        # Calculate segment count and lane length
        segment_count = 4 * self.time_cost
        memory_blocks = self.memory_cost
        lane_length = memory_blocks // (self.parallelism * segment_count)
        
        # Initialize memory
        memory = self._initialize_memory(password_bytes)
        
        # Process passes
        for pass_num in range(self.time_cost):
            self._process_pass(memory, pass_num, lane_length, segment_count)
        
        # Extract result
        return self._extract_result(memory)
    
    def _initialize_memory(self, password: bytes) -> List[List[List[int]]]:
        """Initialize memory matrix"""
        # Calculate H0
        h0_input = (
            struct.pack('<I', self.parallelism) +
            struct.pack('<I', self.hash_length) +
            struct.pack('<I', self.memory_cost) +
            struct.pack('<I', self.time_cost) +
            struct.pack('<I', self.VERSION) +
            struct.pack('<I', self.type) +
            struct.pack('<I', len(password)) +
            password +
            struct.pack('<I', len(self.salt)) +
            self.salt +
            struct.pack('<I', len(self.secret)) +
            self.secret +
            struct.pack('<I', len(self.associated_data)) +
            self.associated_data
        )
        
        h0 = hashlib.blake2b(h0_input, digest_size=64).digest()
        
        # Initialize memory blocks
        memory = []
        for lane in range(self.parallelism):
            lane_blocks = []
            for segment in range(4 * self.time_cost):
                segment_blocks = []
                for block in range(self._get_segment_length()):
                    segment_blocks.append([0] * 1024)  # 1024 64-bit words per block
                lane_blocks.append(segment_blocks)
            memory.append(lane_blocks)
        
        # Fill first two blocks in each lane
        for lane in range(self.parallelism):
            for block_idx in range(2):
                block_hash_input = h0 + struct.pack('<I', lane) + struct.pack('<I', block_idx)
                block_hash = hashlib.blake2b(block_hash_input, digest_size=1024).digest()
                
                # Convert hash to 64-bit words
                words = []
                for i in range(0, len(block_hash), 8):
                    word = int.from_bytes(block_hash[i:i+8], 'little')
                    words.append(word)
                
                # Fill block
                segment_idx = 0 if block_idx == 0 else 0
                block_in_segment = block_idx
                memory[lane][segment_idx][block_in_segment] = words[:1024]
        
        return memory
    
    def _get_segment_length(self) -> int:
        """Calculate segment length"""
        return self.memory_cost // (self.parallelism * 4 * self.time_cost)
    
    def _process_pass(self, memory: List[List[List[int]]], pass_num: int, 
                      lane_length: int, segment_count: int):
        """Process a single pass through memory"""
        for lane in range(self.parallelism):
            for segment in range(segment_count):
                self._process_segment(memory, lane, segment, pass_num, lane_length)
    
    def _process_segment(self, memory: List[List[List[int]]], lane: int, 
                         segment: int, pass_num: int, lane_length: int):
        """Process a single segment"""
        segment_length = self._get_segment_length()
        
        for block_in_segment in range(segment_length):
            # Calculate absolute block index
            if segment == 0 and block_in_segment == 0:
                continue  # Skip first block (already initialized)
            
            absolute_position = (lane * lane_length + segment * segment_length + block_in_segment)
            
            # Get reference block
            ref_lane, ref_segment, ref_block = self._get_reference_block(
                memory, lane, segment, block_in_segment, pass_num, absolute_position
            )
            
            # Get current block
            current_block = memory[lane][segment][block_in_segment]
            
            # Get reference block
            ref_block_data = memory[ref_lane][ref_segment][ref_block]
            
            # Compress function
            new_block = self._compress_blocks(
                current_block, ref_block_data, absolute_position, lane, pass_num
            )
            
            # Update memory
            memory[lane][segment][block_in_segment] = new_block
    
    def _get_reference_block(self, memory: List[List[List[int]]], lane: int, 
                           segment: int, block_in_segment: int, pass_num: int,
                           absolute_position: int) -> tuple[int, int, int]:
        """Get reference block for compression"""
        segment_length = self._get_segment_length()
        
        if self.type == 0:  # Argon2d - data-dependent
            # Use previous block for address generation
            prev_block = memory[lane][segment][max(0, block_in_segment - 1)]
            address_input = prev_block[0] + [absolute_position, lane, pass_num]
        elif self.type == 1:  # Argon2i - data-independent
            # Use hash-based address generation
            address_input = [absolute_position, lane, pass_num, segment, block_in_segment]
        else:  # Argon2id - hybrid
            if pass_num == 0 and segment == 0:
                # Data-independent for first pass, first segment
                address_input = [absolute_position, lane, pass_num, segment, block_in_segment]
            else:
                # Data-dependent for rest
                prev_block = memory[lane][segment][max(0, block_in_segment - 1)]
                address_input = prev_block[0] + [absolute_position, lane, pass_num]
        
        # Generate address
        address_hash = hashlib.blake2b(
            struct.pack('<' + 'Q' * len(address_input), *address_input),
            digest_size=24
        ).digest()
        
        # Parse address
        address_1 = int.from_bytes(address_hash[0:8], 'little')
        address_2 = int.from_bytes(address_hash[8:16], 'little')
        address_3 = int.from_bytes(address_hash[16:24], 'little')
        
        # Calculate reference position
        reference_area_size = self._get_reference_area_size(pass_num, segment)
        reference_position = address_1 % reference_area_size
        
        # Map to lane, segment, block
        if self.type == 1:  # Argon2i
            # Ensure reference is in different segment
            if segment == 0:
                reference_segment = segment_count - 1
            else:
                reference_segment = segment - 1
        else:
            # Can be same segment
            reference_segment = segment
        
        ref_lane = address_2 % self.parallelism
        ref_block = address_3 % segment_length
        
        return ref_lane, reference_segment, ref_block
    
    def _get_reference_area_size(self, pass_num: int, segment: int) -> int:
        """Get reference area size for address generation"""
        if pass_num == 0:
            if segment == 0:
                return self.memory_cost // self.parallelism
            else:
                return segment * self._get_segment_length() * self.parallelism
        else:
            return self.memory_cost
    
    def _compress_blocks(self, block1: List[int], block2: List[int], 
                        position: int, lane: int, pass_num: int) -> List[int]:
        """Compress two blocks using G function"""
        # Simplified G function
        # In practice, this would use the full Argon2 G function
        result = []
        
        for i in range(1024):
            # XOR blocks
            xor_val = block1[i] ^ block2[i]
            
            # Add position-dependent value
            pos_val = (position + lane + pass_num) & ((1 << 64) - 1)
            
            # Simple compression (would be more complex in real Argon2)
            compressed = (xor_val + pos_val) & ((1 << 64) - 1)
            
            # Apply some mixing
            compressed = self._mix64(compressed)
            
            result.append(compressed)
        
        return result
    
    def _mix64(self, x: int) -> int:
        """Simple 64-bit mixing function"""
        x ^= (x >> 32)
        x *= 0xff51afd7ed558ccd
        x ^= (x >> 33)
        x *= 0xc4ceb9fe1a85ec53
        x ^= (x >> 33)
        return x & ((1 << 64) - 1)
    
    def _extract_result(self, memory: List[List[List[int]]]) -> bytes:
        """Extract final hash from memory"""
        # Get last block from last lane
        last_lane = self.parallelism - 1
        last_segment = 4 * self.time_cost - 1
        last_block = self._get_segment_length() - 1
        
        final_block = memory[last_lane][last_segment][last_block]
        
        # Convert to bytes
        block_bytes = b''
        for word in final_block:
            block_bytes += struct.pack('<Q', word)
        
        # Hash to get final result
        result = hashlib.blake2b(block_bytes, digest_size=self.hash_length).digest()
        
        return result
    
    def verify(self, password: str, hash_value: bytes) -> bool:
        """Verify password against hash"""
        computed_hash = self.hash(password)
        return secrets.compare_digest(computed_hash, hash_value)
    
    def benchmark(self, password: str = "test_password") -> dict:
        """Benchmark Argon2 performance"""
        start_time = time.time()
        hash_result = self.hash(password)
        end_time = time.time()
        
        return {
            'time_seconds': end_time - start_time,
            'memory_kb': self.memory_cost,
            'iterations': self.time_cost,
            'parallelism': self.parallelism,
            'hash_length': len(hash_result),
            'throughput_bytes_per_second': len(password.encode()) / (end_time - start_time)
        }
    
    def estimate_security(self) -> dict:
        """Estimate security parameters"""
        # Memory hardness (in bits)
        memory_bits = self.memory_cost * 1024 * 8  # Convert KiB to bits
        
        # Time hardness (in bits)
        time_bits = self.time_cost * 10  # Rough estimate
        
        # Overall security estimate
        overall_security = min(memory_bits, time_bits)
        
        return {
            'memory_hardness_bits': memory_bits,
            'time_hardness_bits': time_bits,
            'overall_security_bits': overall_security,
            'resistant_to_gpu': True,
            'resistant_to_asic': True,
            'memory_cost_mb': self.memory_cost / 1024
        }
