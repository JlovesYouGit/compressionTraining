"""
SPHINCS+ Hash-Based Signature Implementation
Based on SPHINCS+ specification for stateless hash-based signatures
"""

import hashlib
import secrets
import struct
from typing import Tuple, List, Optional
from bitstring import BitArray

class SPHINCSPlus:
    """
    Simplified SPHINCS+ implementation for educational purposes
    In production, use the official PQ-Crypto library
    """
    
    def __init__(self, security_level: int = 128):
        """
        Initialize SPHINCS+ with security level
        128, 192, or 256 bits of security
        """
        self.security_level = security_level
        
        # Set parameters based on security level
        if security_level == 128:
            self.n = 32  # Hash output size in bytes
            self.m = 32  # Message hash size
            self.h = 64  # Tree height
            self.d = 8   # Layers
            self.w = 16  # Winternitz parameter
            self.k = 32  # FORS tree height
            self.a = 12  # FORS trees number
        elif security_level == 192:
            self.n = 48
            self.m = 48
            self.h = 66
            self.d = 8
            self.w = 16
            self.k = 33
            self.a = 14
        else:  # 256
            self.n = 64
            self.m = 64
            self.h = 68
            self.d = 9
            self.w = 16
            self.k = 35
            self.a = 17
    
    def _hash(self, data: bytes, hash_type: str = 'shake256') -> bytes:
        """Hash function using SHAKE256"""
        if hash_type == 'shake256':
            shake = hashlib.shake_256()
            shake.update(data)
            return shake.digest(self.n)
        elif hash_type == 'sha256':
            return hashlib.sha256(data).digest()
        else:
            return hashlib.sha512(data).digest()
    
    def _prf(self, key: bytes, addr: bytes) -> bytes:
        """Pseudo-random function"""
        return self._hash(key + addr, 'shake256')
    
    def _h_msg(self, r: bytes, pk_seed: bytes, pk_root: bytes, msg: bytes) -> bytes:
        """Message hashing"""
        data = r + pk_seed + pk_root + msg
        return self._hash(data, 'shake256')
    
    def _gen_seed(self, seed: bytes, addr: bytes) -> bytes:
        """Seed generation for trees"""
        return self._prf(seed, addr)
    
    def _wots_gen_pk(self, seed: bytes, pk_seed: bytes, addr: bytes) -> bytes:
        """Generate WOTS+ public key"""
        sk = self._wots_gen_sk(seed, addr)
        return self._wots_pk_from_sig(sk, pk_seed, addr)
    
    def _wots_gen_sk(self, seed: bytes, addr: bytes) -> List[bytes]:
        """Generate WOTS+ secret key"""
        len_wots = self._wots_len()
        sk = []
        
        for i in range(len_wots):
            addr_idx = addr + struct.pack('>I', i)
            sk_i = self._prf(seed, addr_idx)
            sk.append(sk_i)
        
        return sk
    
    def _wots_len(self) -> int:
        """Calculate WOTS+ length"""
        len_1 = (8 * self.n) // (self.w - 1)
        len_2 = (self._log2(len_1 * (self.w - 1)) + 1) // (self.w - 1)
        return len_1 + len_2
    
    def _log2(self, x: int) -> int:
        """Calculate base-2 logarithm"""
        return x.bit_length() - 1
    
    def _wots_pk_from_sig(self, sk: List[bytes], pk_seed: bytes, addr: bytes) -> bytes:
        """Derive WOTS+ public key from secret key"""
        len_wots = self._wots_len()
        pk = b''
        
        for i in range(len_wots):
            # Apply chain function
            pk_i = self._chain(sk[i], 0, self.w - 1, pk_seed, addr + struct.pack('>I', i))
            pk += pk_i
        
        return self._hash(pk, 'shake256')
    
    def _chain(self, x: bytes, start: int, steps: int, pk_seed: bytes, addr: bytes) -> bytes:
        """WOTS+ chain function"""
        if steps == 0:
            return x
        
        current = x
        for i in range(steps):
            addr_step = addr + struct.pack('>I', start + i)
            current = self._hash(current + pk_seed + addr_step, 'shake256')
        
        return current
    
    def _wots_sign(self, msg: bytes, sk: List[bytes], pk_seed: bytes, addr: bytes) -> List[bytes]:
        """WOTS+ signing"""
        len_wots = self._wots_len()
        
        # Convert message to base-w representation
        msg_wots = self._base_w(msg, len_wots)
        
        sig = []
        for i in range(len_wots):
            # Apply chain function with appropriate number of steps
            sig_i = self._chain(sk[i], 0, msg_wots[i], pk_seed, addr + struct.pack('>I', i))
            sig.append(sig_i)
        
        return sig
    
    def _base_w(self, msg: bytes, out_len: int) -> List[int]:
        """Convert bytes to base-w representation"""
        bits = 8 * len(msg)
        basew = []
        
        for i in range(out_len):
            offset = i * (self.w - 1)
            if offset >= bits:
                basew.append(0)
            else:
                byte_idx = offset // 8
                bit_idx = offset % 8
                
                if byte_idx >= len(msg):
                    val = 0
                else:
                    val = msg[byte_idx]
                    val >>= bit_idx
                
                val &= (1 << (self.w - 1)) - 1
                basew.append(val)
        
        return basew
    
    def _frs_gen_pk(self, sk_seed: bytes, pk_seed: bytes, addr: bytes) -> bytes:
        """Generate FORS public key"""
        # Simplified FORS implementation
        return self._hash(sk_seed + pk_seed + addr, 'shake256')
    
    def _fors_sign(self, msg: bytes, sk_seed: bytes, pk_seed: bytes, addr: bytes) -> Tuple[List[bytes], bytes]:
        """FORS signing"""
        # Simplified FORS implementation
        sig = []
        for i in range(self.a):
            addr_idx = addr + struct.pack('>I', i)
            sig_i = self._prf(sk_seed, addr_idx)
            sig.append(sig_i)
        
        pk = self._fors_gen_pk(sk_seed, pk_seed, addr)
        return sig, pk
    
    def _treehash(self, sk_seed: bytes, pk_seed: bytes, addr: bytes, height: int) -> bytes:
        """Tree hash function"""
        if height == 0:
            return self._wots_gen_pk(sk_seed, pk_seed, addr)
        
        # Simplified tree hash
        left = self._treehash(sk_seed, pk_seed, addr + b'\x00', height - 1)
        right = self._treehash(sk_seed, pk_seed, addr + b'\x01', height - 1)
        
        return self._hash(left + right + pk_seed + addr, 'shake256')
    
    def keygen(self) -> Tuple[bytes, bytes]:
        """
        Generate key pair
        Returns (public_key, private_key)
        """
        # Generate seeds
        sk_seed = secrets.token_bytes(self.n)
        sk_prf = secrets.token_bytes(self.n)
        pk_seed = secrets.token_bytes(self.n)
        
        # Generate root public key
        addr = b'\x00' * 32  # Address buffer
        pk_root = self._treehash(sk_seed, pk_seed, addr, self.h)
        
        # Construct public key
        public_key = pk_root + pk_seed
        
        # Construct private key
        private_key = sk_seed + sk_prf + pk_seed + pk_root
        
        return public_key, private_key
    
    def sign(self, message: bytes, private_key: bytes) -> bytes:
        """
        Sign a message
        Returns signature
        """
        # Parse private key
        sk_seed = private_key[:self.n]
        sk_prf = private_key[self.n:2*self.n]
        pk_seed = private_key[2*self.n:3*self.n]
        pk_root = private_key[3*self.n:4*self.n]
        
        # Generate randomizer
        r = self._prf(sk_prf, b'\x00' * 32)
        
        # Compute message digest
        msg_digest = self._h_msg(r, pk_seed, pk_root, message)
        
        # Parse message digest for indexes
        idx_tree = int.from_bytes(msg_digest[:8], 'big')
        idx_leaf = int.from_bytes(msg_digest[8:16], 'big')
        
        # Build signature
        sig = r
        
        # FORS signature
        fors_addr = struct.pack('>QQ', idx_tree, idx_leaf)
        fors_sig, fors_pk = self._fors_sign(msg_digest[16:], sk_seed, pk_seed, fors_addr)
        sig += b''.join(fors_sig)
        
        # WOTS signature
        wots_addr = struct.pack('>QQ', idx_tree, idx_leaf)
        wots_sk = self._wots_gen_sk(sk_seed, wots_addr)
        wots_sig = self._wots_sign(msg_digest, wots_sk, pk_seed, wots_addr)
        sig += b''.join(wots_sig)
        
        # Authentication path (simplified)
        auth_path = self._gen_auth_path(sk_seed, pk_seed, idx_tree, idx_leaf)
        sig += auth_path
        
        return sig
    
    def verify(self, message: bytes, signature: bytes, public_key: bytes) -> bool:
        """
        Verify a signature
        Returns True if valid, False otherwise
        """
        # Parse public key
        pk_root = public_key[:self.n]
        pk_seed = public_key[self.n:2*self.n]
        
        # Parse signature
        r = signature[:self.n]
        sig_offset = self.n
        
        # Compute message digest
        msg_digest = self._h_msg(r, pk_seed, pk_root, message)
        
        # Parse indexes
        idx_tree = int.from_bytes(msg_digest[:8], 'big')
        idx_leaf = int.from_bytes(msg_digest[8:16], 'big')
        
        # Verify FORS signature (simplified)
        fors_sig_len = self.a * self.n
        fors_sig = signature[sig_offset:sig_offset + fors_sig_len]
        sig_offset += fors_sig_len
        
        # Verify WOTS signature (simplified)
        wots_sig_len = self._wots_len() * self.n
        wots_sig = signature[sig_offset:sig_offset + wots_sig_len]
        sig_offset += wots_sig_len
        
        # Verify authentication path (simplified)
        auth_path = signature[sig_offset:]
        
        # Simplified verification - in practice, this would be much more complex
        computed_pk = self._hash(fors_sig + wots_sig + auth_path, 'shake256')
        
        return computed_pk == pk_root
    
    def _gen_auth_path(self, sk_seed: bytes, pk_seed: bytes, idx_tree: int, idx_leaf: int) -> bytes:
        """Generate authentication path"""
        # Simplified authentication path generation
        auth_path = b''
        for i in range(self.h):
            node_addr = struct.pack('>QQI', idx_tree, idx_leaf >> (i + 1), i)
            auth_node = self._treehash(sk_seed, pk_seed, node_addr, 1)
            auth_path += auth_node
        
        return auth_path
