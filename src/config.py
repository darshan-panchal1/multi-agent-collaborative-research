import os
import logging
from dotenv import load_dotenv
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Initialize logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

def get_groq_api_key():
    """
    Retrieves and validates the Groq API key from environment variables.
    
    Returns:
        str: The validated API key.
    
    Raises:
        ValueError: If the key is missing.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "gsk_":
        logger.error("GROQ_API_KEY not found or incomplete in environment.")
        raise ValueError(
            "GROQ_API_KEY not found. Please set it in the .env file.\n"
            "Get your free key at https://console.groq.com/keys"
        )
    return api_key

def get_model_client(model_type: str = "fast"):
    """
    Creates an OpenAI-compatible model client for Groq API.
    
    AutoGen v0.4 uses OpenAIChatCompletionClient which supports OpenAI-compatible APIs.
    We configure it to point to Groq's endpoint.
    
    Args:
        model_type (str): Either "fast" (8B model) or "smart" (70B model)
        
    Returns:
        OpenAIChatCompletionClient: Configured model client
    """
    api_key = get_groq_api_key()
    
    # Model selection based on type
    if model_type == "fast":
        model_name = os.getenv("MODEL_FAST", "llama-3.1-8b-instant")
        temperature = 0.5
    elif model_type == "smart":
        model_name = os.getenv("MODEL_SMART", "llama-3.3-70b-versatile")
        temperature = 0.3
    else:
        raise ValueError(f"Invalid model_type: {model_type}. Use 'fast' or 'smart'")
    
    logger.info(f"Initializing {model_type} model: {model_name}")
    
    # Determine model family for AutoGen v0.4.7+
    if "llama" in model_name.lower():
        family = "llama"
    elif "mixtral" in model_name.lower():
        family = "mixtral"
    elif "gemma" in model_name.lower():
        family = "gemma"
    else:
        family = "unknown"
    
    # Create OpenAI-compatible client pointing to Groq
    # AutoGen v0.4.7+ requires complete ModelInfo with 'family' field
    try:
        client = OpenAIChatCompletionClient(
            model=model_name,
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            model_info={
                "vision": False,
                "function_calling": True,
                "json_output": True,
                "family": family,
            },
        )
    except Exception as e:
        # Fallback: Try without model_info (let AutoGen use defaults)
        logger.warning(f"Failed to create client with model_info: {e}")
        logger.info("Retrying without model_info...")
        client = OpenAIChatCompletionClient(
            model=model_name,
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )
    
    return client

# Model constants
MODEL_SMART = os.getenv("MODEL_SMART", "llama-3.3-70b-versatile")
MODEL_FAST = os.getenv("MODEL_FAST", "llama-3.1-8b-instant")