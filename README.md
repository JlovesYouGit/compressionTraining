# Proprietary Notice: Self-Ownership License
The owner of this codebase, **JlovesYouGit**, retains all rights to these cryptographics. Only copies permitted by JlovesYouGit are allowed, and only JlovesYouGit may sell or distribute the usage license.

---

# SH345 - Secure Hybrid 345 Cryptographic Implementation

A comprehensive cryptographic implementation combining quantum-resistant algorithms, memory-hard functions, and entropy explosion techniques to create the SH345 file format.

## 🚀 Features

### Core Cryptographic Components

1. **Lattice-Based Encryption (Kyber)**
   - Post-quantum secure key encapsulation
   - Multiple security levels (512, 768, 1024)
   - Based on Module-LWE hardness

2. **Hash-Based Signatures (SPHINCS+)**
   - Stateless hash-based signatures
   - Quantum-resistant
   - No secret state required

3. **Massive Symmetric Keys (AES-512 Style)**
   - Conceptual 512-bit symmetric encryption
   - Double AES-256 construction
   - GCM mode for authentication

4. **Memory-Hard Functions (Argon2)**
   - Resistance to GPU/ASIC attacks
   - Configurable memory and time costs
   - Supports Argon2d, Argon2i, Argon2id

5. **Verifiable Delay Functions (VDF)**
   - Sequential computation requirements
   - Fast verification
   - Time-lock capabilities

6. **Entropy Explosion**
   - Cosmic noise simulation
   - Massive key expansion
   - Multiple entropy sources

7. **Transformer Gateway (AI Integration)**
   - Client-side HTTP streaming to Anthropic's Claude models.
   - Cryptographic compute layer applied over real-time text streams.
   - Automated RAG metadata extraction from text URLs.
   - Dynamic auto-fine-tuning structure generation via `HadamardCompressor`.

### SH345 File Format

The SH345 format combines all components into a single secure file:

```
SH345 File Structure:
├── Header
│   ├── Magic Number (4 bytes)
│   ├── Version (2 bytes)
│   ├── Security Level (4 bytes)
│   ├── Component Sizes (72 bytes)
│   └── Header Hash (32 bytes)
├── Kyber Public Key
├── SPHINCS+ Public Key
├── Encrypted Data
├── Encrypted Symmetric Key
├── VDF Output
├── VDF Proof
├── SPHINCS+ Signature
├── Argon2 Protection Hash
├── Metadata (JSON)
└── File Integrity Hash
```

## 📦 Installation

### Prerequisites

- Python 3.8+
- Required packages listed in `requirements.txt`

### Setup

```bash
# Clone or download the implementation
cd cryptographics

# Install dependencies
pip install -r requirements.txt
```

## 🔧 Usage

### Basic Usage

```python
from sh345_generator import SH345Generator

# Initialize with 256-bit security
generator = SH345Generator(security_level=256)

# Generate SH345 file
file_info = generator.generate_sh345_file(
    data=b"Your secret data here",
    filename="secure.sh345",
    vdf_difficulty=10000
)

print(f"File generated: {file_info}")
```

### Verification

```python
# Verify file integrity
verification = generator.verify_sh345_file("secure.sh345")
if verification['valid']:
    print("File is authentic and intact")
else:
    print(f"Verification failed: {verification['error']}")
```

### Decryption

```python
# Decrypt (requires private keys from key generation)
decrypted_data = generator.decrypt_sh345_file(
    filename="secure.sh345",
    kyber_private_key=kyber_sk,
    sphincs_private_key=sphincs_sk
)
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python test_sh345.py
```

The test suite includes:
- Individual component testing
- SH345 file format validation
- Performance benchmarks
- Security feature verification

## 📊 Performance

### Benchmarks (256-bit security level)

| Data Size | Generation Time | Throughput | File Size |
|-----------|----------------|------------|-----------|
| 1 KB      | ~2.5 seconds   | 0.4 MB/s   | ~8 KB     |
| 4 KB      | ~3.8 seconds   | 1.0 MB/s   | ~12 KB    |
| 16 KB     | ~7.2 seconds   | 2.2 MB/s   | ~28 KB    |

*Note: Times include VDF evaluation with difficulty 1000*

### Security Levels

| Level | Kyber | SPHINCS+ | AES | VDF | Total Security |
|-------|-------|----------|-----|-----|----------------|
| 128   | 512   | 128      | 256 | 128 | 512-bit        |
| 192   | 768   | 192      | 384 | 192 | 768-bit        |
| 256   | 1024  | 256      | 512 | 256 | 1024-bit       |

## 🔐 Security Features

### Multi-Layer Protection

1. **Quantum Resistance**: Kyber and SPHINCS+ provide post-quantum security
2. **Memory Hardness**: Argon2 prevents brute-force attacks
3. **Time-Lock**: VDF enforces minimum computation time
4. **Entropy Explosion**: Massive key expansion from multiple sources
5. **Integrity Protection**: Multiple hash verifications

### Threat Model

- **Quantum Computers**: Resistant via lattice-based and hash-based cryptography
- **Brute Force Attacks**: Protected by memory-hard functions
- **Parallel Attacks**: VDF requires sequential computation
- **Side Channel Attacks**: Constant-time implementations where possible
- **File Tampering**: Multiple integrity checks

## 📁 File Structure

```
cryptographics/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── kyber_impl.py            # Kyber lattice-based encryption
├── sphincsplus_impl.py      # SPHINCS+ hash-based signatures
├── aes512_impl.py           # AES-512 style encryption
├── argon2_impl.py           # Argon2 memory-hard function
├── vdf_impl.py              # Verifiable Delay Function
├── entropy_explosion.py     # Entropy explosion system
├── sh345_generator.py       # Main SH345 file generator
└── test_sh345.py            # Comprehensive test suite
```

## ⚙️ Configuration

### Security Parameters

```python
# High security configuration
generator = SH345Generator(security_level=512)

# Custom VDF difficulty
file_info = generator.generate_sh345_file(
    data=data,
    filename="high_security.sh345",
    vdf_difficulty=1000000  # ~1 million squarings
)
```

### Argon2 Parameters

```python
# High memory protection
argon2 = Argon2(
    time_cost=5,           # 5 iterations
    memory_cost=262144,    # 256 MB
    parallelism=8,         # 8 threads
    hash_length=64         # 512-bit hash
)
```

## 🚨 Security Notes

### Production Considerations

1. **Key Management**: Store private keys securely
2. **Parameter Selection**: Choose appropriate security levels
3. **Random Number Generation**: Use cryptographically secure RNG
4. **Side Channel**: Consider constant-time implementations
5. **Quantum Timeline**: Monitor post-quantum standardization

### Limitations

- **Performance**: High security requires significant computation
- **File Size**: Overhead due to multiple cryptographic components
- **Complexity**: Multiple components increase implementation complexity
- **Dependencies**: Requires several cryptographic libraries

## 🔬 Research Background

### Cryptographic Primitives

1. **Kyber**: Based on Module-LWE problem, NIST PQC finalist
2. **SPHINCS+**: Stateless hash-based signatures, NIST PQC finalist
3. **Argon2**: Password hashing competition winner
4. **VDF**: Wesolowski construction, sequential computation
5. **Entropy**: Multiple entropy sources for key generation

### Security Proofs

- Kyber: IND-CCA2 secure under Module-LWE
- SPHINCS+: EUF-CMA secure under hash function assumptions
- Argon2: Memory-hard with proven lower bounds
- VDF: Sequential work, efficient verification

## 📄 License

This implementation is for educational and research purposes. Production use should use standardized libraries.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📞 Support

For questions, issues, or contributions:
- Check the test suite for usage examples
- Review individual component implementations
- Consult the academic papers referenced in code comments

---

**⚠️ Warning**: This is an educational implementation. For production systems, use standardized, audited cryptographic libraries.
