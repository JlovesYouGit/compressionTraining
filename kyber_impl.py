"""
Kyber Lattice-Based Encryption Implementation
Based on CRYSTALS-Kyber specification
"""

import numpy as np
import hashlib
import secrets
from typing import Tuple, List
from bitstring import BitArray

class Kyber:
    """
    Simplified Kyber implementation for educational purposes
    In production, use the official PQ-Crypto library
    """
    
    def __init__(self, security_level: int = 768):
        """
        Initialize Kyber with security level
        512, 768, or 1024 bits of security
        """
        self.security_level = security_level
        self.n = 256  # Polynomial degree
        self.q = 3329  # Modulus
        
        # Set parameters based on security level
        if security_level == 512:
            self.k = 2  # Number of polynomials
            self.eta1 = 3
            self.eta2 = 2
            self.du = 10
            self.dv = 4
        elif security_level == 768:
            self.k = 3
            self.eta1 = 2
            self.eta2 = 2
            self.du = 10
            self.dv = 4
        else:  # 1024
            self.k = 4
            self.eta1 = 2
            self.eta2 = 2
            self.du = 11
            self.dv = 5
    
    def _generate_polynomial(self) -> np.ndarray:
        """Generate a random polynomial"""
        return np.random.randint(0, self.q, size=self.n, dtype=np.int64)
    
    def _ntt_transform(self, poly: np.ndarray) -> np.ndarray:
        """Number Theoretic Transform (simplified)"""
        # In practice, this would be a proper NTT implementation
        # This is a placeholder for demonstration
        return np.fft.fft(poly) % self.q
    
    def _intt_transform(self, poly: np.ndarray) -> np.ndarray:
        """Inverse Number Theoretic Transform (simplified)"""
        # In practice, this would be a proper INTT implementation
        # This is a placeholder for demonstration
        return np.round(np.fft.ifft(poly)).astype(np.int64) % self.q
    
    def _sample_noise(self, eta: int) -> np.ndarray:
        """Sample from centered binomial distribution"""
        samples = []
        for _ in range(self.n):
            # Simplified noise sampling
            noise = np.sum(np.random.randint(0, 2, size=eta)) - eta // 2
            samples.append(noise % self.q)
        return np.array(samples)
    
    def keygen(self) -> Tuple[bytes, bytes]:
        """
        Generate public and private keys
        Returns (public_key, private_key)
        """
        # Generate secret vector
        s = [self._generate_polynomial() for _ in range(self.k)]
        # Generate error vector
        e = [self._generate_polynomial() for _ in range(self.k)]
        
        # Generate matrix A
        A = [[self._generate_polynomial() for _ in range(self.k)] for _ in range(self.k)]
        
        # Compute public key: t = A * s + e
        t = []
        for i in range(self.k):
            t_poly = np.zeros(self.n, dtype=np.int64)
            for j in range(self.k):
                # Simplified polynomial multiplication
                t_poly += np.convolve(A[i][j], s[j])[:self.n] % self.q
            t_poly = (t_poly + e[i]) % self.q
            t.append(t_poly)
        
        # Serialize keys
        public_key = self._serialize_public_key(t, A)
        private_key = self._serialize_private_key(s, e, t, A)
        
        return public_key, private_key
    
    def _serialize_public_key(self, t: List[np.ndarray], A: List[List[np.ndarray]]) -> bytes:
        """Serialize public key to bytes"""
        data = bytearray()
        data.extend(self.security_level.to_bytes(4, 'big'))
        
        for poly in t:
            for coeff in poly:
                data.extend(int(coeff).to_bytes(2, 'big'))
        
        # Hash the matrix A for space efficiency
        A_hash = hashlib.sha256(str(A).encode()).digest()
        data.extend(A_hash)
        
        return bytes(data)
    
    def _serialize_private_key(self, s: List[np.ndarray], e: List[np.ndarray], 
                              t: List[np.ndarray], A: List[List[np.ndarray]]) -> bytes:
        """Serialize private key to bytes"""
        data = bytearray()
        
        for poly in s:
            for coeff in poly:
                data.extend(int(coeff).to_bytes(2, 'big'))
        
        for poly in e:
            for coeff in poly:
                data.extend(int(coeff).to_bytes(2, 'big'))
        
        return bytes(data)
    
    def encapsulate(self, public_key: bytes) -> Tuple[bytes, bytes]:
        """
        Encapsulate shared secret
        Returns (ciphertext, shared_secret)
        """
        # Parse public key
        t, A = self._parse_public_key(public_key)
        
        # Generate random message
        m = self._generate_polynomial()
        
        # Generate noise
        r = [self._sample_noise(self.eta1) for _ in range(self.k)]
        e1 = [self._sample_noise(self.eta2) for _ in range(self.k)]
        e2 = self._sample_noise(self.eta2)
        
        # Compute ciphertext
        u = []
        for i in range(self.k):
            u_poly = np.zeros(self.n, dtype=np.int64)
            for j in range(self.k):
                u_poly += np.convolve(A[j][i], r[j])[:self.n] % self.q
            u_poly = (u_poly + e1[i]) % self.q
            u.append(u_poly)
        
        v = np.zeros(self.n, dtype=np.int64)
        for i in range(self.k):
            v += np.convolve(t[i], r[i])[:self.n] % self.q
        v = (v + e2 + m) % self.q
        
        # Generate shared secret
        shared_secret = hashlib.sha256(str(m).encode()).digest()
        
        # Serialize ciphertext
        ciphertext = self._serialize_ciphertext(u, v)
        
        return ciphertext, shared_secret
    
    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """
        Decapsulate shared secret
        Returns shared_secret
        """
        # Parse ciphertext and private key
        u, v = self._parse_ciphertext(ciphertext)
        s, e, t, A = self._parse_private_key(private_key)
        
        # Recover message
        m_prime = np.zeros(self.n, dtype=np.int64)
        for i in range(self.k):
            m_prime -= np.convolve(s[i], u[i])[:self.n] % self.q
        m_prime = (v + m_prime) % self.q
        
        # Generate shared secret
        shared_secret = hashlib.sha256(str(m_prime).encode()).digest()
        
        return shared_secret
    
    def _parse_public_key(self, public_key: bytes) -> Tuple[List[np.ndarray], List[List[np.ndarray]]]:
        """Parse public key from bytes"""
        # Simplified parsing - in practice, this would be more robust
        security_level = int.from_bytes(public_key[:4], 'big')
        
        t = []
        offset = 4
        for i in range(self.k):
            poly = []
            for j in range(self.n):
                coeff = int.from_bytes(public_key[offset:offset+2], 'big')
                poly.append(coeff)
                offset += 2
            t.append(np.array(poly))
        
        # Reconstruct A from hash (simplified)
        A_hash = public_key[offset:]
        A = [[self._generate_polynomial() for _ in range(self.k)] for _ in range(self.k)]
        
        return t, A
    
    def _parse_private_key(self, private_key: bytes) -> Tuple:
        """Parse private key from bytes"""
        s = []
        e = []
        offset = 0
        
        # Parse s
        for i in range(self.k):
            poly = []
            for j in range(self.n):
                coeff = int.from_bytes(private_key[offset:offset+2], 'big')
                poly.append(coeff)
                offset += 2
            s.append(np.array(poly))
        
        # Parse e
        for i in range(self.k):
            poly = []
            for j in range(self.n):
                coeff = int.from_bytes(private_key[offset:offset+2], 'big')
                poly.append(coeff)
                offset += 2
            e.append(np.array(poly))
        
        return s, e, None, None
    
    def _serialize_ciphertext(self, u: List[np.ndarray], v: np.ndarray) -> bytes:
        """Serialize ciphertext to bytes"""
        data = bytearray()
        
        for poly in u:
            for coeff in poly:
                data.extend(int(coeff).to_bytes(2, 'big'))
        
        for coeff in v:
            data.extend(int(coeff).to_bytes(2, 'big'))
        
        return bytes(data)
    
    def _parse_ciphertext(self, ciphertext: bytes) -> Tuple[List[np.ndarray], np.ndarray]:
        """Parse ciphertext from bytes"""
        u = []
        offset = 0
        
        for i in range(self.k):
            poly = []
            for j in range(self.n):
                coeff = int.from_bytes(ciphertext[offset:offset+2], 'big')
                poly.append(coeff)
                offset += 2
            u.append(np.array(poly))
        
        v = []
        for j in range(self.n):
            coeff = int.from_bytes(ciphertext[offset:offset+2], 'big')
            v.append(coeff)
            offset += 2
        
        return u, np.array(v)
