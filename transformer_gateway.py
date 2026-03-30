import os
import re
import json
import urllib.request
import urllib.error
from typing import Dict, Any, Generator, List, Optional

# Importing the compute layer from local cryptographic methods
from hadamard_compression import HadamardCompressor

class TransformerGateway:
    """
    Gateway connecting the application to AI Transformer models via HTTP SSE.
    Forces Cryptographics as the main compute layer to overlap data flow,
    compress, parse, and re-organize network word information dynamically.
    Auto-trains the model on any URL-type data intercepted in user messages.
    """

    def __init__(self, api_key: str = None, model: str = "claude-3-5-sonnet-20241022", transform_size: int = 512):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "MOCK_KEY_FOR_TESTING")
        self.endpoint = "https://api.anthropic.com/v1/messages"
        self.model = model
        self.version = "2023-06-01"
        
        # Initialize Cryptographics Compute Layer (Hadamard Transform)
        self.compressor = HadamardCompressor(size=transform_size)
        self.network_cache_file = "network_data_field.txt"
        
    def extract_and_train_from_urls(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Scans input text for URLs. If found, fetches the HTTP data, converts it into
        RAG (Retrieval-Augmented Generation) structured metadata blocks, and triggers
        an automated fine-tuning job via the cryptographic compression method.
        """
        urls = re.findall(r'(https?://[^\s]+)', text)
        if not urls:
            return None
            
        print(f"🔗 Detected {len(urls)} URL(s) in input data. Initiating RAG Auto-Training Protocol...")
        rag_dataset = []
        parsed_domains = []
        
        for url in urls:
            try:
                # Parse what the next word is after https://
                domain_match = re.search(r'https?://(?:www\.)?([^/\.]+)', url)
                domain = domain_match.group(1) if domain_match else "unknown_source"
                parsed_domains.append(domain)
                
                # Fetch URL Data
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=5) as response:
                    html_content = response.read().decode('utf-8', errors='ignore')
                    
                    # Create Structured Metadata Block (RAG format)
                    rag_block = {
                        "metadata": {
                            "source_url": url,
                            "type": "rag_document",
                            "status": "valid"
                        },
                        "content": html_content[:2000] # Limit size for demonstration
                    }
                    
                    # Formatting as a fine-tuning conversation dataset pair
                    rag_dataset.append({
                        "role": "user",
                        "content": f"What information is available at {url}?"
                    })
                    rag_dataset.append({
                        "role": "assistant",
                        "content": f"Based on the RAG metadata extraction, the content is: {rag_block['content'][:500]}..."
                    })
                    
            except Exception as e:
                print(f"⚠️ Failed to parse URL {url} into RAG metadata: {e}")
                
        if rag_dataset and parsed_domains:
            # Join parsed domains for the job name if there are multiple URLs
            job_domain_name = "_".join(set(parsed_domains))
            
            # Auto-Train model via our Cryptographic Compression Method
            print(f"📚 RAG Metadata Structured. Queuing Auto-Training for source(s): {job_domain_name}")
            return self.fine_tune_model(rag_dataset, job_name=f"auto_rag_{job_domain_name}_training")
            
        return None
        
    def invoke_network_stream(self, messages: List[Dict[str, str]], max_tokens: int = 1024) -> Generator[Dict[str, Any], None, None]:
        """
        Connects client-side HTTP to the model endpoint. Captures server-sent events,
        intercepts the content to save as txt data, applies cryptographic transformation algorithms,
        and feeds the structured data back into the network outputs.
        """
        # --- AUTO-TRAINING INTERCEPT ---
        # Intercept and process any URLs in the user's latest message
        latest_msg = messages[-1].get("content", "")
        if "http" in latest_msg:
            self.extract_and_train_from_urls(latest_msg)
            
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "messages": messages,
            "stream": True
        }
        
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": self.version,
            "content-type": "application/json",
            "accept": "text/event-stream"
        }
        
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req) as response:
                with open(self.network_cache_file, "a", encoding="utf-8") as f:
                    # Save initialization mark in text parameter
                    f.write(f"\n[INVOCATION_START] - Input: {messages[-1]['content'][:40]}\n")
                    
                    for line in response:
                        line = line.decode("utf-8").strip()
                        if line.startswith("data: "):
                            data_str = line[len("data: "):]
                            if data_str == "[DONE]":
                                break
                            
                            try:
                                data_json = json.loads(data_str)
                            except json.JSONDecodeError:
                                continue
                            
                            # Parse model output word stream
                            if data_json.get("type") == "content_block_delta":
                                delta = data_json.get("delta", {})
                                if delta.get("type") == "text_delta":
                                    text_chunk = delta.get("text", "")
                                    
                                    # Save uncompressed txt data field
                                    f.write(text_chunk)
                                    f.flush()
                                    
                                    # Overlap Data Flow -> Pass via cryptographic compute layer
                                    # Reorganize and compress the words natively
                                    raw_target_bytes = text_chunk.encode("utf-8")
                                    if len(raw_target_bytes) > 0:
                                        crypto_state = self.compressor.compress_equation_output(raw_target_bytes, compression_ratio=0.8)
                                    else:
                                        crypto_state = b""
                                        
                                    yield {
                                        "text": text_chunk,
                                        "crypto_signature": crypto_state,
                                        "crypto_length": len(crypto_state)
                                    }
                                    
                    f.write("\n[INVOCATION_END]\n")
                    
        except urllib.error.URLError as e:
            # Re-feed network error
            yield {"error": f"Endpoint HTTP Connection Failed: {str(e)}", "text": "", "crypto_signature": b"", "crypto_length": 0}

    def fine_tune_model(self, dataset: List[Dict[str, Any]], job_name: str = "custom-gateway-ft") -> Dict[str, Any]:
        """
        Fine-Tuning pipeline for Claude/Transformer models using custom datasets.
        Developers can fine-tune models by uploading data, but here the gateway
        pre-processes, compresses, and re-parses dataset content via the cryptographic
        compute layer before it's used for training.

        Typically requires specific API access or hosted solutions (like AWS Bedrock/Anthropic Console).
        """
        print(f"🔧 Starting Fine-Tuning Preparation for Job: {job_name}")
        processed_dataset = []
        
        # 1. Re-organize and compress data via the compute layer
        for item in dataset:
            # Convert training example to network bytes
            raw_text = json.dumps(item).encode("utf-8")
            
            # Apply cryptographic transforms / compression
            compressed_data = self.compressor.compress_equation_output(raw_text, compression_ratio=0.85)
            
            # Save the formatted dataset entry
            processed_dataset.append({
                "original_size": len(raw_text),
                "gateway_compressed_size": len(compressed_data),
                "payload_signature": compressed_data.hex()[:64] + "..."
            })
            
        print(f"✅ Processed {len(dataset)} dataset items through Cryptographic Gateway.")
        
        # 2. Mock submission to Fine-Tuning API (like Anthropic's or via `transformers` library)
        training_payload = {
            "base_model": self.model,
            "job_name": job_name,
            "hyperparameters": {
                "epochs": 3,
                "learning_rate": 2e-5
            },
            "training_data_reference": f"gateway_processed_dataset_{job_name}.jsonl"
        }
        
        print("🚀 Submitting compressed dataset to Fine-Tuning API endpoint...")
        # Example POST to https://api.anthropic.com/v1/fine_tuning/jobs
        
        return {
            "status": "training_queued",
            "job_details": training_payload,
            "gateway_stats": {
                "total_samples": len(processed_dataset),
                "compute_layer_used": "HadamardCompressor"
            }
        }

def example_network_feed():
    """
    Shows how the transformer initializes and loops back data into the structure.
    Now includes auto-training from captured URL types in the user prompt.
    """
    print("🌐 Initializing Gateway: Binding cryptographics layer...")
    gateway = TransformerGateway()
    
    # Prompt the gateway with a message containing a URL word
    target_url = "https://anthropic.com/research"
    messages = [{"role": "user", "content": f"Can you summarize this page and auto-train your model? {target_url}"}]
    print("📡 Sending data and opening client-side HTTP SSE...")
    print("=" * 60)
    
    # Wait for model output and intercept the stream
    for packet in gateway.invoke_network_stream(messages, max_tokens=100):
        if "error" in packet and packet['error']:
            print(f"🛑 Network Override: {packet['error']}")
            print("Note: Provide a valid ANTHROPIC_API_KEY environment variable to test real endpoints.")
            break
            
        print(f"📝 Raw Text: {repr(packet['text']):<15} | 🔐 Compute Overlap Size: {packet['crypto_length']} bytes")

if __name__ == "__main__":
    example_network_feed()
