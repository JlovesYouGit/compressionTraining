"""
Hadamard Compression for Cryptographic Generation Cycles
Applies Hadamard transform to compress and optimize equation processing
"""

import numpy as np
import hashlib
import struct
import math
from typing import List, Tuple, Dict, Any

class HadamardCompressor:
    """
    Hadamard-based compression for cryptographic equation processing
    Reduces computational complexity while maintaining cryptographic properties
    """
    
    def __init__(self, size: int = 256):
        """
        Initialize Hadamard compressor
        
        Args:
            size: Size for Hadamard matrix (must be power of 2)
        """
        self.size = self._next_power_of_2(size)
        self.hadamard_matrix = self._generate_hadamard_matrix()
    
    def _next_power_of_2(self, n: int) -> int:
        """Find next power of 2 greater than or equal to n"""
        return 1 if n == 0 else 2**(n - 1).bit_length()
    
    def _generate_hadamard_matrix(self) -> np.ndarray:
        """Generate Hadamard matrix of appropriate size"""
        # Start with H1 = [[1, 1], [1, -1]]
        H = np.array([[1, 1], [1, -1]], dtype=np.int64)
        
        # Recursively build larger Hadamard matrices
        while H.shape[0] < self.size:
            n = H.shape[0]
            H = np.block([
                [H, H],
                [H, -H]
            ])
        
        return H[:self.size, :self.size]
    
    def hadamard_transform(self, data: np.ndarray) -> np.ndarray:
        """
        Apply Hadamard transform to data
        
        Args:
            data: Input data as numpy array
            
        Returns:
            Transformed data
        """
        # Pad data to correct size if needed
        if len(data) < self.size:
            padded_data = np.zeros(self.size, dtype=np.int64)
            padded_data[:len(data)] = data
            data = padded_data
        elif len(data) > self.size:
            data = data[:self.size]
        
        # Apply Hadamard transform
        transformed = np.dot(self.hadamard_matrix, data)
        
        return transformed
    
    def inverse_hadamard_transform(self, data: np.ndarray) -> np.ndarray:
        """
        Apply inverse Hadamard transform
        
        Args:
            data: Transformed data
            
        Returns:
            Original data
        """
        # For Hadamard matrices, H^-1 = (1/n) * H
        inverse_transformed = np.dot(self.hadamard_matrix, data) / self.size
        return inverse_transformed
    
    def compress_equation_output(self, equation_data: bytes, 
                              compression_ratio: float = 0.5) -> bytes:
        """
        Compress equation output using Hadamard transform
        
        Args:
            equation_data: Raw output from cryptographic equation
            compression_ratio: Target compression ratio (0.0 to 1.0)
            
        Returns:
            Compressed data
        """
        # Convert bytes to integer array
        data_array = np.frombuffer(equation_data, dtype=np.uint8)
        
        # Apply Hadamard transform
        transformed = self.hadamard_transform(data_array.astype(np.int64))
        
        # Keep only significant coefficients based on compression ratio
        num_coefficients = int(len(transformed) * compression_ratio)
        
        # Find largest coefficients by magnitude
        indices = np.argsort(np.abs(transformed))[-num_coefficients:]
        compressed_coeffs = transformed[indices]
        
        # Create compressed representation
        compressed_data = bytearray()
        compressed_data.extend(struct.pack('<I', len(equation_data)))  # Original size
        compressed_data.extend(struct.pack('<I', num_coefficients))  # Number of coeffs
        compressed_data.extend(struct.pack('<I', self.size))  # Transform size
        
        # Store indices and coefficients
        for i, coeff in zip(indices, compressed_coeffs):
            compressed_data.extend(struct.pack('<I', i))  # Index
            compressed_data.extend(struct.pack('<q', coeff))  # Coefficient
        
        return bytes(compressed_data)
    
    def decompress_equation_output(self, compressed_data: bytes) -> bytes:
        """
        Decompress equation output from Hadamard compression
        
        Args:
            compressed_data: Compressed equation data
            
        Returns:
            Decompressed data
        """
        # Parse compressed data
        offset = 0
        original_size = struct.unpack('<I', compressed_data[offset:offset+4])[0]
        offset += 4
        
        num_coefficients = struct.unpack('<I', compressed_data[offset:offset+4])[0]
        offset += 4
        
        transform_size = struct.unpack('<I', compressed_data[offset:offset+4])[0]
        offset += 4
        
        # Reconstruct transformed array
        reconstructed = np.zeros(transform_size, dtype=np.int64)
        
        for _ in range(num_coefficients):
            index = struct.unpack('<I', compressed_data[offset:offset+4])[0]
            offset += 4
            coeff = struct.unpack('<q', compressed_data[offset:offset+8])[0]
            offset += 8
            reconstructed[index] = coeff
        
        # Apply inverse Hadamard transform
        decompressed = self.inverse_hadamard_transform(reconstructed)
        
        # Convert back to bytes
        decompressed_bytes = decompressed[:original_size].astype(np.uint8).tobytes()
        
        return decompressed_bytes
    
    def compress_equation_sequence(self, equation_outputs: List[bytes]) -> Dict[str, Any]:
        """
        Compress a sequence of equation outputs
        
        Args:
            equation_outputs: List of outputs from different equations
            
        Returns:
            Compression results with metadata
        """
        print("🗜️  Applying Hadamard Compression to Equation Sequence")
        
        compressed_outputs = []
        original_sizes = []
        compressed_sizes = []
        
        for i, output in enumerate(equation_outputs):
            print(f"   📐 Compressing equation {i+1}: {len(output)} bytes")
            
            # Compress individual equation output
            compressed = self.compress_equation_output(output, compression_ratio=0.6)
            compressed_outputs.append(compressed)
            original_sizes.append(len(output))
            compressed_sizes.append(len(compressed))
        
        # Calculate overall compression statistics
        total_original = sum(original_sizes)
        total_compressed = sum(compressed_sizes)
        overall_ratio = total_compressed / total_original
        
        # Combine all compressed outputs
        combined_compressed = bytearray()
        combined_compressed.extend(struct.pack('<I', len(equation_outputs)))  # Number of equations
        
        for i, compressed in enumerate(compressed_outputs):
            combined_compressed.extend(struct.pack('<I', len(compressed)))  # Compressed size
            combined_compressed.extend(compressed)
        
        result = {
            'compressed_data': bytes(combined_compressed),
            'original_total_size': total_original,
            'compressed_total_size': total_compressed,
            'compression_ratio': overall_ratio,
            'space_saved': total_original - total_compressed,
            'individual_compressions': list(zip(original_sizes, compressed_sizes)),
            'num_equations': len(equation_outputs)
        }
        
        print(f"   📊 Compression Results:")
        print(f"      Original: {total_original} bytes")
        print(f"      Compressed: {total_compressed} bytes")
        print(f"      Ratio: {overall_ratio:.3f}")
        print(f"      Space Saved: {result['space_saved']} bytes ({(1-overall_ratio)*100:.1f}%)")
        
        return result
    
    def decompress_equation_sequence(self, compressed_data: bytes) -> List[bytes]:
        """
        Decompress a sequence of equation outputs
        
        Args:
            compressed_data: Combined compressed equation outputs
            
        Returns:
            List of decompressed equation outputs
        """
        offset = 0
        num_equations = struct.unpack('<I', compressed_data[offset:offset+4])[0]
        offset += 4
        
        decompressed_outputs = []
        
        for i in range(num_equations):
            compressed_size = struct.unpack('<I', compressed_data[offset:offset+4])[0]
            offset += 4
            
            compressed_output = compressed_data[offset:offset+compressed_size]
            offset += compressed_size
            
            # Decompress individual equation output
            decompressed = self.decompress_equation_output(compressed_output)
            decompressed_outputs.append(decompressed)
        
        return decompressed_outputs
    
    def optimize_equation_processing(self, data: bytes, 
                                 equation_functions: List[callable]) -> Dict[str, Any]:
        """
        Optimize equation processing using Hadamard compression
        Processes equations, compresses outputs, then processes compressed data
        
        Args:
            data: Input data for equations
            equation_functions: List of equation functions to apply
            
        Returns:
            Optimization results
        """
        print("🚀 Optimizing Equation Processing with Hadamard Compression")
        
        # Step 1: Process all equations
        print("📐 Step 1: Processing Equations")
        equation_outputs = []
        processing_times = []
        
        import time
        for i, eq_func in enumerate(equation_functions):
            start_time = time.time()
            output = eq_func(data)
            end_time = time.time()
            
            equation_outputs.append(output)
            processing_times.append(end_time - start_time)
            print(f"   Equation {i+1}: {len(output)} bytes in {processing_times[-1]:.4f}s")
        
        # Step 2: Compress equation outputs
        print("\n🗜️  Step 2: Compressing Equation Outputs")
        compression_result = self.compress_equation_sequence(equation_outputs)
        
        # Step 3: Process compressed data (example: apply additional transform)
        print("\n🔄 Step 3: Processing Compressed Data")
        compressed_processing_start = time.time()
        
        # Apply additional Hadamard transform to compressed data
        compressed_array = np.frombuffer(compression_result['compressed_data'], dtype=np.uint8)
        compressed_transformed = self.hadamard_transform(compressed_array.astype(np.int64))
        
        compressed_processing_time = time.time() - compressed_processing_start
        
        # Step 4: Decompress if needed
        print("\n📤 Step 4: Decompressing Results")
        decompression_start = time.time()
        
        # Convert back to bytes for decompression
        compressed_bytes = compressed_transformed.astype(np.uint8).tobytes()
        decompressed_outputs = self.decompress_equation_sequence(compressed_bytes)
        
        decompression_time = time.time() - decompression_start
        
        # Calculate optimization metrics
        original_processing_time = sum(processing_times)
        total_optimized_time = original_processing_time + compression_result['compression_ratio'] + compressed_processing_time + decompression_time
        
        optimization_result = {
            'original_processing_time': original_processing_time,
            'compression_time': compression_result['compression_ratio'],
            'compressed_processing_time': compressed_processing_time,
            'decompression_time': decompression_time,
            'total_optimized_time': total_optimized_time,
            'space_savings': compression_result['space_saved'],
            'compression_ratio': compression_result['compression_ratio'],
            'speedup_factor': original_processing_time / total_optimized_time if total_optimized_time > 0 else 0,
            'equation_outputs': equation_outputs,
            'decompressed_outputs': decompressed_outputs
        }
        
        print(f"\n📊 Optimization Results:")
        print(f"   Original Processing: {original_processing_time:.4f}s")
        print(f"   Total Optimized: {total_optimized_time:.4f}s")
        print(f"   Speedup Factor: {optimization_result['speedup_factor']:.2f}x")
        print(f"   Space Savings: {optimization_result['space_savings']} bytes")
        
        return optimization_result
    
    def hadamard_mix_equations(self, equation_outputs: List[bytes]) -> bytes:
        """
        Mix equation outputs using Hadamard transform for enhanced security
        
        Args:
            equation_outputs: List of equation outputs to mix
            
        Returns:
            Mixed output
        """
        print("🔀 Mixing Equation Outputs with Hadamard Transform")
        
        # Convert all outputs to arrays and pad to same size
        max_size = max(len(output) for output in equation_outputs)
        arrays = []
        
        for output in equation_outputs:
            array = np.zeros(max_size, dtype=np.int64)
            array[:len(output)] = np.frombuffer(output, dtype=np.uint8)
            arrays.append(array)
        
        # Stack arrays and apply 2D Hadamard transform
        stacked = np.stack(arrays)
        
        # Apply Hadamard transform along both dimensions
        mixed_2d = np.dot(self.hadamard_matrix[:len(arrays), :len(arrays)], stacked)
        mixed_final = np.dot(mixed_2d, self.hadamard_matrix[:max_size, :max_size])
        
        # Convert back to bytes
        mixed_bytes = mixed_final.flatten().astype(np.uint8).tobytes()
        
        print(f"   📊 Mixed {len(equation_outputs)} equations into {len(mixed_bytes)} bytes")
        
        return mixed_bytes
    
    def analyze_compression_quality(self, original_data: bytes, 
                                compressed_data: bytes) -> Dict[str, float]:
        """
        Analyze the quality of Hadamard compression
        
        Args:
            original_data: Original uncompressed data
            compressed_data: Compressed data
            
        Returns:
            Quality metrics
        """
        # Decompress to compare
        decompressed = self.decompress_equation_output(compressed_data)
        
        # Calculate metrics
        if len(original_data) != len(decompressed):
            # Pad shorter one
            max_len = max(len(original_data), len(decompressed))
            orig_padded = original_data + b'\x00' * (max_len - len(original_data))
            decomp_padded = decompressed + b'\x00' * (max_len - len(decompressed))
        else:
            orig_padded = original_data
            decomp_padded = decompressed
        
        # Mean Squared Error
        orig_array = np.frombuffer(orig_padded, dtype=np.uint8)
        decomp_array = np.frombuffer(decomp_padded, dtype=np.uint8)
        
        mse = np.mean((orig_array.astype(np.float64) - decomp_array.astype(np.float64))**2)
        
        # Peak Signal-to-Noise Ratio
        if mse > 0:
            psnr = 20 * math.log10(255 / math.sqrt(mse))
        else:
            psnr = float('inf')
        
        # Compression ratio
        compression_ratio = len(compressed_data) / len(original_data)
        
        # Entropy preservation
        def calculate_entropy(data):
            freq = {}
            for byte in data:
                freq[byte] = freq.get(byte, 0) + 1
            entropy = 0.0
            for count in freq.values():
                p = count / len(data)
                if p > 0:
                    entropy -= p * math.log2(p)
            return entropy
        
        orig_entropy = calculate_entropy(original_data)
        decomp_entropy = calculate_entropy(decompressed)
        entropy_preservation = min(decomp_entropy / orig_entropy, 1.0) if orig_entropy > 0 else 1.0
        
        return {
            'mse': mse,
            'psnr': psnr,
            'compression_ratio': compression_ratio,
            'entropy_preservation': entropy_preservation,
            'space_savings': 1 - compression_ratio
        }

# Example usage functions for integration with linear equation generator
def apply_hadamard_compression_to_equations(equation_outputs: List[bytes]) -> Dict[str, Any]:
    """
    Apply Hadamard compression to a list of equation outputs
    
    Args:
        equation_outputs: List of outputs from cryptographic equations
        
    Returns:
        Compression results and optimized processing
    """
    compressor = HadamardCompressor(size=512)
    
    # Compress the sequence
    compression_result = compressor.compress_equation_sequence(equation_outputs)
    
    # Mix equations for enhanced security
    mixed_output = compressor.hadamard_mix_equations(equation_outputs)
    
    # Analyze compression quality for each equation
    quality_metrics = []
    for i, output in enumerate(equation_outputs):
        compressed = compressor.compress_equation_output(output)
        quality = compressor.analyze_compression_quality(output, compressed)
        quality_metrics.append(quality)
    
    return {
        'compression_result': compression_result,
        'mixed_output': mixed_output,
        'quality_metrics': quality_metrics,
        'num_equations': len(equation_outputs)
    }

def benchmark_hadamard_compression():
    """Benchmark Hadamard compression performance"""
    print("🏁 Benchmarking Hadamard Compression")
    print("=" * 50)
    
    compressor = HadamardCompressor(size=256)
    
    # Test with different data sizes
    test_sizes = [1024, 4096, 16384]
    
    for size in test_sizes:
        test_data = secrets.token_bytes(size)
        
        # Compression benchmark
        import time
        start_time = time.time()
        compressed = compressor.compress_equation_output(test_data)
        compression_time = time.time() - start_time
        
        # Decompression benchmark
        start_time = time.time()
        decompressed = compressor.decompress_equation_output(compressed)
        decompression_time = time.time() - start_time
        
        # Quality analysis
        quality = compressor.analyze_compression_quality(test_data, compressed)
        
        print(f"\n📊 Data Size: {size} bytes")
        print(f"   Compression: {compression_time:.4f}s")
        print(f"   Decompression: {decompression_time:.4f}s")
        print(f"   Ratio: {quality['compression_ratio']:.3f}")
        print(f"   Space Savings: {quality['space_savings']:.1%}")
        print(f"   PSNR: {quality['psnr']:.2f} dB")
        print(f"   Entropy Preservation: {quality['entropy_preservation']:.3f}")

if __name__ == "__main__":
    import secrets
    benchmark_hadamard_compression()
