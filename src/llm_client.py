import os
from groq import Groq
from typing import Dict, Any, Optional
import json
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    """Client for Groq API interactions"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "llama3-70b-8192"):
        api_key = api_key or os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable is required. Please set it in Railway environment variables.")
        
        try:
            print(f"Attempting to initialize Groq client with API key: {api_key[:10]}...")
            # Try different initialization methods for compatibility
            try:
                self.client = Groq(api_key=api_key)
                print("✅ Groq client initialized successfully with api_key parameter")
            except TypeError as e:
                print(f"TypeError with api_key parameter: {e}")
                if "proxies" in str(e):
                    # This is the known proxies issue - try without any extra parameters
                    try:
                        # Set the API key as environment variable temporarily
                        old_key = os.environ.get('GROQ_API_KEY')
                        os.environ['GROQ_API_KEY'] = api_key
                        self.client = Groq()
                        if old_key:
                            os.environ['GROQ_API_KEY'] = old_key
                        else:
                            del os.environ['GROQ_API_KEY']
                        print("✅ Groq client initialized successfully using environment variable")
                    except Exception as e2:
                        print(f"Environment variable method also failed: {e2}")
                        raise e2
                else:
                    # Other TypeError - try fallback
                    try:
                        self.client = Groq()
                        self.client.api_key = api_key
                        print("✅ Groq client initialized successfully with fallback method")
                    except Exception as e2:
                        print(f"Fallback method also failed: {e2}")
                        raise e2
        except Exception as e:
            print(f"❌ Could not initialize Groq client: {e}")
            print(f"Error type: {type(e)}")
            self.client = None
            
        self.model = model
        
    def generate_chat(self, 
                     prompt_template: str,
                     template_vars: Dict[str, Any],
                     temperature: float = 0.7,
                     max_tokens: int = 2000) -> str:
        """Generate chat content using the prompt template"""
        
        # Format the prompt with variables - safer approach
        try:
            formatted_prompt = prompt_template.format(**template_vars)
        except (KeyError, IndexError, ValueError) as e:
            print(f"Template formatting error: {e}")
            # Manual replacement as fallback
            formatted_prompt = prompt_template
            for key, value in template_vars.items():
                formatted_prompt = formatted_prompt.replace(f"{{{key}}}", str(value))
        
        if not self.client:
            print("Error: Groq client not initialized")
            return ""
            
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": formatted_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error generating chat: {e}")
            return ""
    
    def critique_chat(self, 
                     prompt_template: str,
                     chat_text: str,
                     temperature: float = 0.3,
                     max_tokens: int = 1000) -> Dict[str, Any]:
        """Critique chat content and return structured feedback"""
        
        formatted_prompt = prompt_template.format(week_chat_text=chat_text)
        
        if not self.client:
            print("Error: Groq client not initialized")
            return {
                "score": 0,
                "fail_reasons": ["Groq client not initialized"],
                "suggested_edits": [],
                "missing_requirements": ["Client initialization failed"],
                "metrics": {
                    "member_initiated": 0,
                    "data_references": 0,
                    "format_pass_rate_pct": 0.0
                }
            }
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": formatted_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Try to parse as JSON
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                # If JSON parsing fails, return a default structure
                return {
                    "score": 0,
                    "fail_reasons": ["Failed to parse critique response"],
                    "suggested_edits": [],
                    "missing_requirements": ["Review all requirements"],
                    "metrics": {
                        "member_initiated": 0,
                        "data_references": 0,
                        "format_pass_rate_pct": 0.0
                    }
                }
                
        except Exception as e:
            print(f"Error critiquing chat: {e}")
            return {
                "score": 0,
                "fail_reasons": [f"API Error: {str(e)}"],
                "suggested_edits": [],
                "missing_requirements": ["Regenerate due to API error"],
                "metrics": {
                    "member_initiated": 0,
                    "data_references": 0,
                    "format_pass_rate_pct": 0.0
                }
            }
    
    def regenerate_chat(self,
                       prompt_template: str,
                       chat_text: str,
                       missing_requirements: list,
                       suggested_edits: list,
                       temperature: float = 0.7,
                       max_tokens: int = 2000) -> str:
        """Regenerate chat based on critique feedback"""
        
        formatted_prompt = prompt_template.format(
            missing_requirements="\n".join(missing_requirements),
            suggested_edits="\n".join(suggested_edits),
            chat_text=chat_text
        )
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": formatted_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Error regenerating chat: {e}")
            return chat_text  # Return original if regeneration fails
