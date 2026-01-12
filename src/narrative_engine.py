from g4f.client import Client
import json
import re

class NarrativeEngine:
    def __init__(self):
        self.client = Client()

    def _create_fallback_script(self, topic: str) -> dict:
        """Creates a proper fallback script when AI generation fails."""
        clean_topic = topic[:100] if len(topic) > 100 else topic
        
        return {
            "hook": f"Have you ever wondered about {clean_topic}? Let me explain why this matters.",
            "body": (
                f"Understanding {clean_topic} requires looking at the bigger picture. "
                f"This concept has fascinated researchers and experts for years. "
                f"When we break it down step by step, we discover surprising connections. "
                f"The fundamentals reveal patterns that affect our daily lives. "
                f"Scientists have studied this extensively, uncovering new insights. "
                f"What makes this particularly interesting is how it influences different fields. "
                f"The implications stretch far beyond what we initially expect. "
                f"Recent discoveries have opened up entirely new perspectives. "
                f"By understanding these core principles, we gain valuable knowledge. "
                f"This information can actually change how we view the world around us."
            ),
            "keywords": ["science", "discovery", "knowledge"]
        }

    def generate_script(self, topic: str) -> dict:
        """Generates a script for a given topic using g4f. Returns dict with 'hook', 'body', and 'keywords'."""
        if not any(ord(c) < 128 for c in topic[:20]):
            print(f"[!] Non-English topic detected. Using fallback English topic.")
            topic = "The Mysteries of the Universe"
        
        print(f"[*] NarrativeEngine: Generating script for '{topic}' using g4f...")
        
        prompt = (
            f"Create a TikTok educational script about '{topic}'. "
            f"CRITICAL: The script MUST be at least 170 words total (hook + body combined). "
            f"Output must be in English only. "
            f"\n\nStructure:\n"
            f"HOOK (2-3 sentences, ~30-40 words): Start with a surprising question or fact that grabs attention.\n"
            f"BODY (8-12 sentences, ~130-150 words): Explain the concept in detail. Break it down step-by-step with examples, context, and interesting facts. Make it educational but engaging.\n"
            f"CONCLUSION (1-2 sentences, ~20-30 words): End with a mind-blowing fact or call-to-action.\n"
            f"\nAlso provide 3 visual keywords (simple English nouns like 'ocean', 'technology', 'space').\n"
            f"\nReturn ONLY valid JSON in this exact format:\n"
            f'{{"hook": "your hook text here", "body": "your body text here", "keywords": ["word1", "word2", "word3"]}}\n'
            f"Do NOT use markdown code blocks. Just raw JSON."
        )

        try:
            # Force PollinationsAI provider
            from g4f.Provider import PollinationsAI
            response = self.client.chat.completions.create(
                model="openai",
                messages=[{"role": "user", "content": prompt}],
                provider=PollinationsAI
            )
            
            if hasattr(response, 'choices'):
                response_text = response.choices[0].message.content
            elif isinstance(response, str):
                response_text = response
            else:
                response_text = str(response)
            
            print(f"[*] Raw API Response: {response_text[:200]}...")
            
            clean_text = response_text.strip()
            clean_text = re.sub(r'```json\s*|\s*```', '', clean_text)
            
            json_match = re.search(r'\{[^{}]*"hook"[^{}]*"body"[^{}]*\}', clean_text, re.DOTALL)
            if json_match:
                clean_text = json_match.group(0)
                if json_match:
                    clean_text = json_match.group(0)
            
            data = json.loads(clean_text)
            
            if not isinstance(data, dict):
                raise ValueError(f"Response is not a dict, it's: {type(data)}")
            
            if 'hook' not in data or 'body' not in data:
                raise ValueError(f"Missing required keys. Got keys: {data.keys()}")
            
            if 'keywords' not in data or not isinstance(data['keywords'], list):
                data['keywords'] = ["science", "education", "learning"]
            
            combined_text = f"{data['hook']} {data['body']}"
            word_count = len(combined_text.split())
            
            print(f"[*] Generated Script ({word_count} words) - Hook: {data['hook'][:50]}...")
            
            if word_count < 120:
                print(f"[!] Script too short ({word_count} words). Expanding...")
                
                hook = data['hook']
                body_base = data['body']
                
                expanded_body = (
                    f"{body_base} "
                    f"Let me break this down step by step. "
                    f"First, understanding {topic} requires looking at its core principles. "
                    f"The concept emerged from years of research and observation. "
                    f"What makes it particularly interesting is how it connects to everyday life. "
                    f"Scientists and experts have studied this extensively, revealing surprising patterns. "
                    f"When you dig deeper, you'll find that {topic} influences more than you might think. "
                    f"The implications stretch across multiple fields and disciplines. "
                    f"Recent discoveries have shown us new perspectives on this subject. "
                    f"Understanding these fundamentals helps us appreciate the bigger picture. "
                    f"This knowledge can actually change how we view the world around us."
                )
                
                data['hook'] = hook
                data['body'] = expanded_body
            
            print(f"[✓] Script generated successfully!")
            return data

        except json.JSONDecodeError as e:
            print(f"[!] JSON Parse Error: {e}")
            print(f"[!] Attempted to parse: {clean_text[:200]}...")
            print(f"[!] Using fallback script")
            return self._create_fallback_script(topic)
            
        except Exception as e:
            print(f"[!] NarrativeEngine Error: {e}")
            print(f"[!] Error type: {type(e).__name__}")
            print(f"[!] Using fallback script for '{topic}'")
            return self._create_fallback_script(topic)

if __name__ == "__main__":
    ne = NarrativeEngine()
    
    # Test 1: Normal topic
    print("=== Test 1: Normal Topic ===")
    script = ne.generate_script("Black Holes")
    print(json.dumps(script, indent=2))
    
    # Test 2: Trending topic
    print("\n=== Test 2: Trending Topic ===")
    script = ne.generate_script("Viral Dance Challenges")
    print(json.dumps(script, indent=2))